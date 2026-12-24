# Conclusiones del cruce: informe US-12 (de79529) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-24 |
| Rama | `fix/casos-prueba` (sobre `main` en `de79529`) |
| Informe analizado | `docs/tests/informe_us-12_de79529.md` (38 tests, 66 commits, salud global 89/100, 0 excluidos por etiqueta) |
| Datos crudos | `docs/tests/1-us-12.csv` (10 412 líneas, 20 columnas) |
| Casos documentados | `docs/tests/us-12-historial-de-sanciones-administrador.md` |
| Implementación de las pruebas | `src/uso/tests/test_historial_de_sanciones_administrador.py` |
| Código revisado (solo lectura) | `src/uso/views.py` (`_levantar`, `sanciones`, `sanciones_de`); `src/uso/services.py` (`incidentes`, `historial_personas`, `filtrar_personas`, `detalle_de`); `src/uso/forms.py` (`FiltroSancionesForm`); `src/personas/forms.py` (`AplicarSancionForm`, `LevantarSancionForm`); `src/personas/services.py` (`aplicar`, `guardar_sancion`, `levantar`, `_avisar_sancion`); `src/personas/admin.py` (`SancionAdmin`); `src/personas/models.py` (`Sancion.clean`, `rehabilita`, `sancion_vigente`); `src/personas/permisos.py`; `src/notificaciones/services.py` (`avisar`); `src/solicitudes/services.py` (`liberar`, `_avisar_resolucion`, `_avisar_cancelacion`); `src/configuracion/models.py` (`Parametros.cargar`); plantillas `uso/sanciones/listado.html`, `_tabla.html`, `detalle.html` y `notificaciones/sancion.txt`; `src/conftest.py`; `src/utiles_pruebas.py` |
| Motor de salud revisado | `../qa-metricas`: `src/domain.js` y `config.json` |
| Heredado del ciclo anterior | 0 Observaciones QA; 0 Notas `Ajuste de salud:`, 0 `Posible falso positivo:`, 0 `Costo explicado:`, 0 `Depende de ADR` |
| Supuestos | 1. `<hash7>` = `de79529`: coincide en el nombre del informe, en su «Último commit» y en el CSV. 2. `docs/adr/adr-us-12-historial-de-sanciones-administrador.md` está en el árbol de trabajo sin commit; se leyó tal como está. 3. AC8-001 y AC8-002 tienen filas FAILED antiguas, pero todas son errores del Setup en código que aún no tenía los módulos; ninguna llega al oráculo. Se tratan como No implementado. 4. `63c714a` (#60) es la auditoría de US-10: lo que agrega a `/admin/` se cuenta como ajeno a US-12 (X). 5. Las reproducciones en commits antiguos (E2) usan las pruebas actuales copiadas sobre cada commit, como hace el runner |

Este documento es la única salida del pipeline 3. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta: cada hallazgo lleva su destino y lo aplica el pipeline 4 (`docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`).

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-9)
5. Defectos reales (D-1 a D-4) y observaciones reales menores (R-1)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-12? Un **falso positivo de salud** es una métrica baja que no se debe a US-12: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Los veredictos y los destinos son los del pipeline 3 del ciclo QA (`docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, sección 10). Cada punto de «Qué hacer» empieza con su destino: A.1 Observación QA, A.2 corrección por código, A.3 `posible_falso_positivo`, A.4 Nota y ajuste de salud, A.5 ADR, A.6 informe rezagado, B pendientes de la herramienta.

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n, con su tipo: FP, X, V, documental u operativo) y cada test las cita. Los defectos reales son D-n y las observaciones reales menores R-n (sección 5).

---

## 2. Resumen

1. **De los 38 tests: 15 sanos, 14 con un costo necesario, 5 con un defecto real, 2 con resultado real y salud FP, y 2 no implementados.** Los 5 con defecto son AC3-004, AC5-001, AC5-003, AC7-001 y AC7-003. Los 2 con salud FP son AC5-002 y AC6-005. Los 2 no implementados son AC8-001 y AC8-002. No hay posibles falsos positivos del resultado.
2. **Hay 4 defectos reales de prioridad Media y una observación menor (Baja); los 5 están reproducidos fuera de pytest.**
   - D-1 (Media): una sanción creada en `/admin/` no avisa a la persona. Es el único que un test detecta (AC7-003). E3: 1 sanción y 0 correos.
   - D-2 (Media): si el correo falla al aplicar una sanción, el administrador ve un error 500, aunque la sanción queda guardada. E5.
   - D-3 (Media): levantar con un identificador de sanción que no es un número responde 500. E7.
   - D-4 (Media): una sanción con término `9999-12-31` responde 500, queda guardada y deja a la persona con error 500 en sus propias páginas. E8.
   - R-1 (Baja): al levantar una sanción se lee dos veces la misma cuenta. E11.
3. **Ninguna baja de salud es una regresión evitable de US-12.** Sin contar los tests en 0, la mayor causa es C-3: la auditoría de US-12 (`287be7d`) agregó una consulta por petición al detalle para comprobar que la persona es solicitante. Es necesaria (la exige AC3-007) y deja 18 tests con valores de 93 a 97. Las dos bajas mayores vienen de otras historias: AC5-002 (85) por el formulario de US-02 y AC6-005 (80) por el bloqueo de cuenta de US-10.
4. **Salud global: 89 en la herramienta, 88,92 en la reproducción M1 (igual en los 38 tests) y 94,67 prevista tras el consumo.** La previsión excluye los 2 tests de AC8 (36 tests) y aplica los ajustes de AC5-002 y AC6-005. Quitando commit a commit los saltos ajenos, la salud es 94,78. Lo que resta es el 0 de AC7-003, que es un defecto real, y el costo necesario de C-3.
5. **No hay posibles falsos positivos del resultado.** E12 introdujo 9 errores a propósito y los 17 tests que debían detectarlos fallaron. Sí hay escenarios sin caso (C-8): D-2, D-3 y D-4 pasaron inadvertidos por eso.
6. **No hay nada heredado que resolver.** Es la primera conclusión de US-12: no había Observaciones ni Notas del QA. Se proponen 2 ajustes de salud, 18 Notas de costo explicado y 2 Notas `Depende de ADR-12-01.`.
7. **Riesgos operativos:**
   - El CSV no tiene filas ajenas a la medición: sus 10 411 filas son de commits de la primera línea de `main`.
   - El fallo de D-2 está escrito igual en otros tres avisos por correo, de otras historias (C-9, A.6).
   - La comprobación de integridad (`sha256sum -c` de los 334 archivos de `docs/tests`, `docs/adr` y `src`, al final del análisis) dio OK en 290. Los otros 44 cambiaron durante el análisis por un trabajo ajeno a este pipeline: los 43 de `docs/tests/diagramas/` ya no están ahí (ahora hay diagramas en `docs/diagramas/`) y `docs/tests/casos-de-uso.md` tiene otro contenido. Ninguno es una entrada de este análisis: los casos, las pruebas, el CSV, el informe de la herramienta, los ADR y el código no cambiaron.

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación en Python del cálculo de salud de `src/domain.js`, con `config.json` | Los 38 tests dan la misma salud que el informe. La global da 88,92, que el informe redondea a 89. Con ella se calcularon los ajustes (sección 6) y los escenarios (sección 7) |
| M2 | Serie por commit de consultas, lecturas, duplicadas y memoria de los 38 tests, y cruce de cada salto con el commit | Saltos de consultas en 7 commits: `d7a12ff`, `7770bef`, `5f55e1f` y `758fc2d` (solo AC5-002, X), `63c714a` (AC6-005, X), `561bba1` (AC6-005, propio) y `287be7d` (19 tests, V) |
| M3 | Tramos de resultado por commit, con su mensaje | 33 tests pasan desde `561bba1` (19 commits), AC6-005 desde `2865189` (30) y AC3-007 desde `287be7d` (9). AC7-003 falla con la misma aserción desde `2865189` (30). AC8-001 y AC8-002 se saltan desde `0036d3b` (29). Ningún test falla después de su primer PASSED |
| M4 | Ruido de memoria sobre código idéntico: 226 pares de fila real y fila copiada | `memoria_peak_mb`: mediana 0,49 KB, p90 1,35 KB, máximo 2,5 KB. `memoria_final_mb`: mediana 0,50 KB, p90 1,38 KB, máximo 2,5 KB. Ningún par supera los 8 KB de tolerancia |
| M5 | Lectura de los 38 casos, las 38 funciones y el código de `main` que ejercitan | El guion del `.md` y los comentarios del `.py` coinciden en los 38 casos. Las observaciones están en cada test (sección 6) |
| E1 | Script Django independiente que ejecuta las funciones de prueba y registra el SQL de cada petición, en `de79529` | Los totales coinciden con el CSV. Desglose por petición en la sección 6 |
| E2 | El mismo script en 14 commits: `2865189`, `be6edc7`, `561bba1`, `d7a12ff`, `50acfac`, `63c714a`, `e6f50ac`, `287be7d`, `eed76db`, `7770bef`, `0ee34aa`, `5f55e1f`, `758fc2d`, `de79529` | 417 conteos comparados con el CSV y 0 distintos. Cada salto queda atribuido a una sentencia (C-1 a C-3) |
| E3 | Alta de una sanción en `/admin/` y desde el detalle, contando los correos | `/admin/`: `302`, 1 sanción, 0 correos. Detalle: `302`, 1 sanción, 1 correo. Con la corrección de D-1, `/admin/` envía 1 correo con el periodo |
| E4 | En `/admin/`, el superusuario adelanta el término de una sanción vigente (31/03 a 09/03) y luego cambia su persona y su motivo | Las dos ediciones se guardan. La sanción deja de regir sin motivo de levantamiento, sin quién la levantó y sin aviso. El historial dice «Sanción terminada». Solo queda la entrada del registro interno de `/admin/` (C-7) |
| E5 | Aplicar una sanción con el envío de correo fallando (`OSError`) | `500`, `AttributeError: 'functools.partial' object has no attribute '__qualname__'`. La sanción queda guardada. Con la corrección de D-2: `302` y 1 sanción |
| E6 | Levantar desde el listado (`POST /configuracion/sanciones/`) sin sesión, como solicitante, como validador y como administrador | Los tres primeros reciben `302` a la puerta y no levantan. Sin motivo, avisa y no levanta. El administrador levanta y vuelve con sus filtros. Cumple, pero ningún caso lo prueba (C-8) |
| E7 | Levantar con el identificador `abc`, vacío, `999999`, un número enorme y sin el campo, en el detalle y en el listado | `abc` y vacío: `500` (`ValueError: Field 'id' expected a number`). Los demás: `404`. Con la corrección de D-3, los cuatro envíos de `abc` y vacío dan `404` y un levantamiento normal sigue dando `302` |
| E8 | Aplicar una sanción con término `9999-12-31` | `500` por `OverflowError`; la sanción queda guardada y sin correo. Después `/solicitar/` y Mis sanciones de la persona responden `500`. El detalle del administrador responde `200`, y levantarla lo arregla. `9999-12-30` funciona. Con la corrección de D-4: `200` con el error en el campo, 0 sanciones y `/solicitar/` en `200` |
| E9 | Aplicar una sanción con inicio en el futuro | Se rechaza con su mensaje. Cumple |
| E10 | Listado con filtro de área y de estado a la vez | Se aplican los dos. Cumple, pero ningún caso los combina (C-8) |
| E11 | Consultas al levantar una sanción, antes y después de la corrección de R-1 | De 10 consultas con 1 repetida a 9 sin repetidas |
| E12 | Mutaciones: 9 errores introducidos a propósito en memoria, uno a la vez, y ejecución de los tests que deberían detectarlos | Todos los tests elegidos fallan: vigencia que ignora el levantamiento (AC1-002, AC2-002, AC5-002, AC5-004); día en UTC (AC1-003); cualquier cuenta es administrador (AC1-006, AC3-006, AC4-005, AC5-005); sin regla de cruce (AC3-005); filtros ignorados (AC2-001, AC2-002); orden por creación (AC2-003); incidentes mal contados (AC1-001, AC1-004, AC2-003, AC2-004); historial de todos (AC4-002); historial cortado en 25 (AC4-003). Sin su `skip`, AC8-001 falla en el oráculo y AC8-002 pasa |
| E13 | Aviso de la resolución de una solicitud (`_avisar_resolucion`) con el correo fallando | El mismo `AttributeError` que en E5 (C-9) |
| P1 | Suite `-m us12` en la copia, SQLite, por turnos: 3 veces tal cual y 3 veces con un equivalente de `ArraySubquery` | Con el equivalente, las 3 veces: 35 pasan, 1 falla (AC7-003) y 2 se saltan, igual que la última columna del informe. Tal cual, fallan además los 10 tests del listado, porque SQLite no admite `ARRAY(...)`: es una limitación del motor de la copia, no del código |

Límites del método:

- Las reproducciones usan SQLite y la herramienta usa PostgreSQL. Los conteos coinciden con el CSV en los 14 commits de E2, pero el listado necesitó un sustituto de `ArraySubquery`, que existe solo en la copia.
- La memoria no se reprodujo: los saltos se atribuyen por commit con el CSV (M2), y M4 muestra que el ruido es menor que la tolerancia.
- E12 cubre 17 de los 35 tests que pasan. Los demás se juzgaron leyendo el oráculo y el código (M5).
- Las acciones simultáneas de dos administradores no se probaron en paralelo, solo en secuencia (ADR-G-12).

---

## 4. Causas transversales

### C-1. El formulario de US-02 medido en AC5-002 (X)

**Qué pasa.** AC5-002 comprueba que la persona puede volver a pedir la sala después de levantarle la sanción. Para eso abre `/solicitar/`, la página de US-02, que creció con otras historias.

**Tests afectados.** AC5-002.

**Evidencia.** Las consultas pasan de 26 a 31. De los 5 saltos, 4 son del formulario (E2):

| Commit | Qué es | Consultas | Sentencia nueva | Tipo |
| --- | --- | --- | --- | --- |
| `d7a12ff` | US-02, publicar solicitantes (#54) | +1 | `personas_area` de la persona | X |
| `287be7d` | Auditoría de US-12 (#61) | +1 | `auth_group`, en el detalle (C-3) | V |
| `7770bef` | Bloques por área (#65) | +1 | `personas_area` por bloque | X |
| `5f55e1f` | US-02, defectos de la auditoría (#68) | +1 | `solicitudes_solicitudbloque` de la semana | X |
| `758fc2d` | US-04, marcas de tope (#69) | +1 | `configuracion_parametros` | X |

En memoria, el único salto persistente mayor que la tolerancia es el de `7770bef`: +98,8 KB de pico y +23,7 KB al final.

**Cómo comprobarlo.** Comparar las sentencias de `GET /solicitar/` en cada commit y en su primer padre, o leer `git diff <hash>^1 <hash> -- src/solicitudes src/agenda`.

**Destino.** A.4 en AC5-002: `consultas_db:sum_80`, `consultas_lectura:sum_80`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90`, con las cifras de la sección 6. La petición no se mueve de fase, porque es la acción que el caso prueba.

### C-2. El bloqueo de la cuenta de US-10 en `/admin/` (X)

**Qué pasa.** La auditoría de US-10 (`63c714a`, #60) hizo que las sanciones de `/admin/` se guarden con `guardar_sancion`, que bloquea la cuenta y vuelve a validar. Evita dos sanciones cruzadas a la vez, y cuesta 5 lecturas más por alta.

**Tests afectados.** AC6-005. AC7-003 hace la misma petición, pero no tiene ningún PASSED, así que no puntúa.

**Evidencia.** AC6-005 pasa de 8 a 14 consultas: +1 en `561bba1` (la revisión de cruce, de US-12) y +5 en `63c714a`. Las 5 son dos comprobaciones de que existe la cuenta, la segunda revisión de cruce, la restricción `_check` y el bloqueo de la cuenta (E2). También traen las 3 duplicadas.

**Cómo comprobarlo.** E2 en `50acfac` frente a `63c714a`, o `git diff 63c714a^1 63c714a -- src/personas`.

**Destino.** A.4 en AC6-005: `consultas_db:sum_80` y `consultas_lectura:sum_80`.

### C-3. Comprobar que la persona es solicitante (V)

**Qué pasa.** Desde `287be7d` (#61, auditoría de US-12), el detalle comprueba primero que la persona tenga el rol de solicitante, solicitudes o sanciones. Si no, responde `404`. Para un solicitante es una lectura más (`auth_group`) por cada petición al detalle.

**Tests afectados.** Los 19 tests que hacen peticiones al detalle como administrador y pasaban antes de `287be7d`: AC3-001 a AC3-005, AC4-001 a AC4-004, AC5-001 a AC5-004, AC6-001 a AC6-004, AC7-001 y AC7-002. En AC5-002 es 1 de sus 5 saltos (C-1). AC3-007 no baja, porque empezó a pasar en ese mismo commit.

**Evidencia.**

- E2: la única sentencia nueva entre `e6f50ac` y `287be7d` es `SELECT … auth_group`, una vez por petición al detalle.
- Es lo que corrigió un defecto real. De `561bba1` a `e6f50ac` (10 commits), AC3-007 falla con `[302, 404] == [404, 404]`: se podía sancionar a un validador.
- No repite ninguna lectura de la petición, así que no es una duplicada evitable.
- Hoy el valor nuevo está en 9 de los 19 commits y la mediana sigue en el anterior. Con un commit más quedan empatados, y con dos la mediana pasa al valor nuevo y estas métricas vuelven a 100 solas.

**Cómo comprobarlo.** `git diff 287be7d^1 287be7d -- src/uso/views.py`, función `sanciones_de`.

**Destino.** A.4, solo Nota `Costo explicado:`, sin ajuste, en los 18 tests que no son AC5-002. El texto está en cada test. La Nota se quita cuando la métrica vuelva a 100.

### C-4. Pico transitorio de 1,88 MB de memoria (FP)

**Qué pasa.** La mayoría de los tests muestra unos 1,88 MB de más en `memoria_peak_mb` y `memoria_final_mb` durante unos pocos commits, y todos vuelven a su valor en `72ac1e6`.

**Tests afectados.** 32 de los 35 con PASSED. En unos aparece ya en su primer PASSED (`561bba1`) y en otros en `d7a12ff`. No aparece en AC5-004 ni en AC6-003, que hacen una petición en el Setup, ni en AC3-007, que empieza a pasar después.

**Evidencia.** M2: la bajada en `72ac1e6` va de 1 869 a 1 879 KB en los 32 tests, sin relación con lo que hace cada uno. Un tamaño fijo que falta cuando ya hubo una petición en el Setup apunta a algo que el proceso carga una sola vez. Los informes de US-10 y US-11 describen el mismo pico.

**Cómo comprobarlo.** Script 12.1 en AC1-001 (desde `561bba1`) y en AC1-002 (desde `d7a12ff`).

**Destino.** B: evidencia para P-1 (un test de control vacío por commit). No baja la salud de ningún test: son 1 o 2 commits de 19.

### C-5. Tramo anacrónico y ventanas de distinto largo (FP)

**Qué pasa.** US-12 llega en `561bba1` (#53), el commit 48 de 66. Antes, las pruebas fallan porque falta el código que usan: `oev.settings`, `Rol`, `Sancion`, `solicitudes.models`, `uso.checkout.services`, `aplicar` o las rutas `sanciones_de` y `panel_sanciones`. Entre `0036d3b` y `be6edc7`, varios tests del listado fallan contra el listado anterior de US-10, que respondía `302` o no mostraba a nadie.

**Tests afectados.** Los 38.

**Evidencia.** M3.

**Cómo comprobarlo.** Script 12.2.

**Destino.** Nada: la salud solo usa filas PASSED.

### C-6. AC8 depende de ADR-12-01 (documental)

**Qué pasa.** AC8 es una pregunta abierta: cuántos incidentes gatillan una sanción y de qué duración. ADR-12-01 (Propuesto) ya recoge las opciones. La Nota de AC8-001 dice «Cuando exista un ADR, el caso pasa a `decision_pendiente`», y qa-1 (etapa 4) pide lo mismo y la Nota `Depende de ADR-XX-NN.`. Ninguno de los dos casos lo refleja.

**Tests afectados.** AC8-001 y AC8-002.

**Evidencia.** E12: sin su `skip`, AC8-001 falla en el oráculo (no se crea ninguna sanción) y AC8-002 pasa, porque hoy nada sanciona automáticamente. AC8-002 solo tendrá valor cuando exista la regla.

**Cómo comprobarlo.** Quitar el `pytest.skip` en una copia y ejecutar los dos casos.

**Destino.**

- A.4: Nota `Depende de ADR-12-01.` en los dos casos.
- A.2: en el `.py`, agregar `@pytest.mark.decision_pendiente` a los dos tests, sin quitar su `pytest.skip`, porque la función tampoco existe. En la Nota de AC8-001, quitar la frase «Cuando exista un ADR, el caso pasa a `decision_pendiente`.».
- A.5: agregar a ADR-12-01 que hoy no existe ninguna sanción automática (E12) y que AC8-002 pasa sin que nadie haya programado la regla.

### C-7. `/admin/` permite terminar o reasignar una sanción sin registro (documental)

**Qué pasa.** AC5 pide que levantar una sanción antes de tiempo deje registrado el motivo, y AC6 que quede el administrador, la fecha y la hora. En `/admin/`, el superusuario puede adelantar el término de una sanción vigente: el efecto es el mismo que levantarla, sin motivo ni registro en el historial. También puede cambiarle la persona o el motivo. `docs/uso.md` documenta que puede acortarla, así que no está claro si es un incumplimiento o una excepción aceptada.

**Tests afectados.** Ninguno: es un escenario sin caso.

**Evidencia.** E4.

**Cómo comprobarlo.** Editar una sanción vigente en `/admin/`, adelantar su término y abrir el detalle de la persona.

**Destino.** A.5: ADR-12-02 nuevo, «Editar una sanción existente en `/admin/`», tipo Conflicto, criterios AC5 y AC6. Opciones:

1. En `/admin/`, una sanción guardada es de solo lectura y se levanta desde el panel. Es la propuesta de QA: cumple los dos criterios con el menor cambio.
2. Se puede editar, pero adelantar el término pide motivo y queda como levantamiento.
3. Se mantiene como está, y AC5 y AC6 dicen que el superusuario queda fuera.

### C-8. Escenarios de los criterios que ningún caso cubre (documental)

**Qué pasa.** Faltan casos para seis escenarios. En tres de ellos hay un defecto que ningún test detecta (D-2, D-3 y D-4).

**Tests afectados.** Ninguno de los actuales cambia.

**Evidencia.** M5, y E5, E6, E7, E8 y E10.

**Cómo comprobarlo.** Buscar en el `.py` un `POST` a `panel_sanciones`: no hay ninguno.

**Destino.** A.2: agregar estos casos, con el mismo guion en el `.md` y en el `.py`. Todos parten de «Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.» y «Un área activa y la solicitante Ana Rojas de esa área.».

| Caso nuevo | Setup propio | Ejecución | Verificación | Hoy |
| --- | --- | --- | --- | --- |
| AC2-006, filtros combinados | Ana con una sanción vigente; Bruno Díaz de la misma área, sin sanción; Carla Soto de otra área, con una sanción vigente. Un administrador con la sesión iniciada | `GET` a `/configuracion/sanciones/` filtrado por el área de Ana y por el estado vigente | Responde `200 OK` y muestra solo a Ana | Pasa (E10) |
| AC3-008, término en la última fecha posible | Un administrador con la sesión iniciada | `POST` al detalle de Ana para aplicar una sanción del `2027-03-10` al `9999-12-31` | La respuesta no es un error del servidor. `/solicitar/` responde `200 OK` con la sesión de Ana | Falla (D-4) |
| AC5-006, levantar desde el listado | Ana con una sanción del 2027-03-01 al 2027-03-31. Un administrador con la sesión iniciada | `POST` a `/configuracion/sanciones/` para levantarla, con el motivo `"Se comprobó que el daño era previo"` | Redirige con `302 Found`. La sanción está levantada, con ese motivo y a nombre del administrador | Pasa (E6) |
| AC5-007, levantar desde el listado sin rol | La misma sanción. Tres clientes: sin sesión, un solicitante y un validador | `POST` a `/configuracion/sanciones/` para levantarla, desde los tres | La sanción no está levantada | Pasa (E6) |
| AC5-008, identificador de sanción manipulado | La misma sanción. Un administrador con la sesión iniciada | `POST` al detalle de Ana para levantar la sanción `abc` y la sanción vacía `""`, con motivo | Las dos respuestas retornan `404 Not Found`. La sanción de Ana no está levantada | Falla (D-3) |
| AC7-004, correo caído | El envío de correo falla con un error de conexión. Un administrador con la sesión iniciada | `POST` al detalle de Ana para aplicar una sanción válida | La respuesta no es un error del servidor. Ana tiene una sola sanción guardada | Falla (D-2) |

### C-9. El mismo fallo de correo en otros tres avisos (operativo)

**Qué pasa.** `aplicar` registra el aviso con `transaction.on_commit(partial(...), robust=True)`. Cuando el aviso falla, Django intenta anotar el nombre de la función, y un `partial` no tiene ese atributo. La opción que debía contener el error produce otro, y la petición responde `500` (D-2). `src/solicitudes/services.py` registra igual otros tres avisos.

**Tests afectados.** Ninguno de US-12.

**Evidencia.** `liberar` (línea 394, cancelación por bloqueo de la sala), `_avisar_resolucion` (línea 427, aceptación o rechazo) y `_avisar_cancelacion` (línea 579). E13 reproduce el error en `_avisar_resolucion`. En los otros dos se afirma por lectura: la construcción es la misma.

**Cómo comprobarlo.** `grep -n -A2 'on_commit' src/solicitudes/services.py`, y resolver una solicitud con `send_mail` fallando.

**Destino.** A.6: corregir los cuatro avisos juntos, por ejemplo con una función en `src/notificaciones/services.py` que registre el aviso tras el commit con una función con nombre.

---

## 5. Defectos reales y observaciones reales menores

### D-1. Una sanción creada en `/admin/` no avisa a la persona (Media). Caso AC7-003

**Qué pasa.** Desde `2865189`, el superusuario crea una sanción en `/admin/`, la sanción queda guardada y vigente, y la persona no recibe ningún correo. AC7 pide avisar «al aplicarse una sanción», sin distinguir por dónde.

**Causa.** `SancionAdmin.save_model` (`src/personas/admin.py`) llama a `guardar_sancion`, que valida y guarda. El aviso lo registra `aplicar` (`src/personas/services.py`), que `/admin/` no usa.

**Reproducción.** E3: alta en `/admin/`, `302`, 1 sanción y 0 correos. La misma sanción desde el detalle envía 1.

**Corrección.** En `save_model`, después de `guardar_sancion(obj)` y solo si `not change`, registrar `_avisar_sancion(obj)` con `transaction.on_commit`, con una función con nombre y no con `partial` (D-2). E3 confirma que así sale 1 correo con el periodo.

**Impacto.** La persona se entera de que está bloqueada cuando intenta pedir la sala. Solo afecta a las sanciones creadas por el superusuario; las del panel sí avisan.

**Destino.** A.1 (Media) en AC7-003.

### D-2. Si el correo falla, aplicar una sanción responde 500 aunque queda guardada (Media). Caso AC7-001

**Qué pasa.** Desde `561bba1`, si el servidor de correo no responde, el administrador ve un error del servidor. La sanción sí quedó guardada y la persona está bloqueada sin aviso. Si el administrador reintenta, el formulario le dice que la sanción se cruza con otra.

**Causa.** `aplicar` (`src/personas/services.py`, línea 259) registra `partial(_avisar_sancion, sancion)` con `robust=True`. Al fallar el aviso, Django 5.2 lee `__qualname__` para anotar el error, y un `partial` no lo tiene.

**Reproducción.** E5: `500`, `AttributeError: 'functools.partial' object has no attribute '__qualname__'`, con 1 sanción guardada.

**Corrección.** Registrar una función en vez de un `partial`: `transaction.on_commit(lambda: _avisar_sancion(sancion), robust=True)`. E5 confirma `302` y 1 sanción. Además, el mensaje de `sanciones_de` dice «se le avisó por correo» aunque el envío haya fallado: conviene que no lo afirme.

**Impacto.** Solo ocurre con el correo caído, pero entonces falla en cada sanción y el error hace creer que no se aplicó. El mismo patrón está en otros tres avisos (C-9).

**Destino.** A.1 (Media) en AC7-001. AC7-001 pasa, porque prueba el envío con el correo funcionando; el caso que lo detecta es AC7-004 (C-8).

### D-3. Levantar con un identificador de sanción que no es un número responde 500 (Media). Caso AC5-003

**Qué pasa.** Un administrador que envía el formulario de levantar con `sancion=abc`, o con el campo vacío, recibe un error del servidor en vez de un `404`. Ocurre en el detalle y en el listado. Ninguna sanción cambia.

**Causa.** `_levantar` (`src/uso/views.py`, línea 64) pasa `request.POST.get("sancion")` sin convertir a `get_object_or_404`. Existe desde `2865189`, cuando la vista estaba en `src/personas/views.py`.

**Reproducción.** E7: `ValueError: Field 'id' expected a number`, con `abc` y con vacío, en las dos rutas.

**Corrección.** Convertir el valor a entero antes de buscar y responder `Http404` si no se puede. E7 confirma `404` en los cuatro envíos y `302` en un levantamiento normal.

**Impacto.** Exige manipular el formulario con una cuenta de administrador, y no expone ni cambia datos. Se deja en Media por ser un error del servidor con una entrada manipulada; el equipo puede bajarla.

**Destino.** A.1 (Media) en AC5-003, el caso de los envíos no válidos al levantar. AC5-003 pasa; el caso que lo detecta es AC5-008 (C-8).

### D-4. Una sanción hasta el 9999-12-31 deja a la persona con error 500 (Media). Caso AC3-004

**Qué pasa.** Si el administrador escribe `9999-12-31` como término, por ejemplo para una sanción «indefinida», recibe un error del servidor. La sanción queda guardada y sin aviso. Desde entonces, `/solicitar/` y Mis sanciones de esa persona también responden `500`.

**Causa.** `Sancion.rehabilita` (`src/personas/models.py`, línea 335) suma un día al término, y `9999-12-31` es la última fecha que Python admite. `Sancion.clean` no pone un máximo.

**Reproducción.** E8: `OverflowError` al aplicar y en las dos páginas de la persona. Con `9999-12-30` no ocurre.

**Corrección.** Rechazar en `Sancion.clean` un término sin día siguiente, con un error en el campo. E8 confirma `200` con el mensaje, 0 sanciones guardadas y `/solicitar/` en `200`. Un máximo más corto, por ejemplo en años, es decisión del equipo.

**Impacto.** Es poco probable, porque necesita esa fecha exacta, pero la persona no ve por qué está bloqueada. El administrador lo puede arreglar levantando la sanción desde el detalle, que sí abre.

**Destino.** A.1 (Media) en AC3-004, el caso de las fechas no válidas. AC3-004 pasa; el caso que lo detecta es AC3-008 (C-8).

### R-1. Levantar una sanción lee dos veces la cuenta de la persona (Baja). Caso AC5-001

**Qué pasa.** Cada levantamiento repite la lectura de `personas_usuario`: 10 consultas, 1 duplicada. Se ve en AC5-001, AC5-002, AC6-002 y AC6-003, desde `561bba1`.

**Causa.** `_levantar` (`src/uso/views.py`) carga la sanción con su persona. `levantar` (`src/personas/services.py`) llama a `refresh_from_db()`, que descarta esa persona, y `_levantar` la vuelve a leer con `sancion.usuario`.

**Reproducción.** E11: en AC5-001, el mismo `SELECT` de `personas_usuario` aparece dos veces en la petición.

**Corrección.** En `_levantar`, guardar `persona = sancion.usuario` antes de llamar a `levantar`, y usar esa variable después. E11: 9 consultas y 0 duplicadas.

**Impacto.** Una consulta por levantamiento, sin efecto visible. No baja la salud, porque es constante desde el primer PASSED.

**Destino.** A.1 (Baja) en AC5-001.

---

## 6. Análisis test por test

### AC1: Datos del listado por usuario

#### Caso AC1-001 · Incidentes y sanción vigente en la fila

- **Salud:** 100.
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Sano.
- **Por qué:**
  - Lee la fila de Ana y exige el número exacto de incidentes (2), el estado «Vigente» y el término 31/03/2027.
  - 8 consultas en los 19 commits, sin saltos.
  - E12: contar solo una pregunta por check-out lo hace fallar.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada
- **¿Se descarta con certeza?:** Sí.

#### Caso AC1-002 · Sanción levantada antes de su término

- **Salud:** 100.
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Sano.
- **Por qué:**
  - El término (31/03) no ha llegado, así que solo el levantamiento puede quitar la vigencia.
  - E12: con una vigencia que mira solo las fechas falla con «La sanción levantada sigue como vigente».
  - 8 consultas constantes; el pico de memoria de `d7a12ff` (+1 877,5 KB) se deshace en el commit siguiente (C-4).
- **Observaciones de la prueba:** Solo exige que no diga «Vigente». Que diga «Levantada» lo cubre AC2-002 con el filtro.
- **Qué hacer:** Nada
- **¿Se descarta con certeza?:** Sí.

#### Caso AC1-003 · Vigencia hasta el día de término

- **Salud:** 100.
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Sano.
- **Por qué:**
  - Prueba los dos lados del límite a la vez: Carla termina hoy y sigue vigente; Diego terminó ayer y no.
  - A las 23:30 de Chile ya es el día siguiente en UTC. E12: calcular el día en UTC lo hace fallar con su propio mensaje.
  - 8 consultas constantes, las mismas con dos personas que con una.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada
- **¿Se descarta con certeza?:** Sí.

#### Caso AC1-004 · Conteo de incidentes con varios check-outs y dos áreas

- **Salud:** 100.
- **Resultado:** PASSED en los 19 commits desde `561bba1`. De `0036d3b` a `be6edc7` falla contra el listado anterior de US-10: primero `302` y después «Ana aparece en 0 filas» (C-5).
- **Veredicto:** Sano.
- **Por qué:**
  - Ana tiene 2 áreas y 3 check-outs, uno sin incidentes: un cruce que multiplicara filas daría un número distinto de 3.
  - Bruno, con 1, comprueba que no se mezclan personas.
  - E12: contar una pregunta por check-out lo hace fallar.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada
- **¿Se descarta con certeza?:** Sí.

#### Caso AC1-005 · Cuentas que no son de solicitante

- **Salud:** 100.
- **Resultado:** PASSED en los 19 commits desde `561bba1`. Antes falla contra el listado anterior de US-10 (C-5).
- **Veredicto:** Sano.
- **Por qué:**
  - Comprueba primero que Ana aparece, así que las tres ausencias (validadora, apoyo y administrador) no pasan por un listado vacío.
  - `historial_personas` decide por rol, solicitudes o sanciones, y las tres cuentas no tienen nada de eso.
  - 8 consultas constantes.
- **Observaciones de la prueba:** No prueba el caso contrario: un validador que sí pidió la sala alguna vez debería aparecer. `docs/uso.md` lo dice, pero no el criterio.
- **Qué hacer:** Nada
- **¿Se descarta con certeza?:** Sí.

#### Caso AC1-006 · Listado sin rol de administrador

- **Salud:** 100.
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Sano.
- **Por qué:**
  - Las tres cuentas (sin sesión, solicitante y validador) reciben una redirección y ninguna respuesta contiene el correo de Ana.
  - E12: si cualquier cuenta pasa por administrador, falla.
  - 6 consultas: 3 del solicitante y 3 del validador. La petición sin sesión no consulta nada.
- **Observaciones de la prueba:** Cubre solo la lectura. El `POST` de levantar en la misma ruta no tiene caso (AC5-007, C-8).
- **Qué hacer:** Nada
- **¿Se descarta con certeza?:** Sí.

### AC2: Filtros y orden del listado

#### Caso AC2-001 · Filtro por área

- **Salud:** 100.
- **Resultado:** PASSED en los 19 commits desde `561bba1`. Antes falla contra el listado anterior de US-10 (C-5).
- **Veredicto:** Sano.
- **Por qué:**
  - Exige a la vez que Ana aparezca y que Bruno, de otra área, no.
  - E12: si el filtro se ignora, falla con «El filtro por área muestra a un solicitante de otra área».
  - 9 consultas, una más que el listado sin filtro, por validar el área elegida.
- **Observaciones de la prueba:** No combina el filtro de área con el de estado. Funciona (E10), pero no tiene caso.
- **Qué hacer:**
  - A.2: agregar el caso AC2-006, filtros combinados (C-8).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC2-002 · Filtro por cada estado de sanción

- **Salud:** 100.
- **Resultado:** PASSED en los 19 commits desde `561bba1`. Antes falla contra el listado anterior de US-10 (C-5).
- **Veredicto:** Sano.
- **Por qué:**
  - Compara la lista completa de cada uno de los cuatro filtros, no solo una presencia.
  - E12: falla con los filtros ignorados y también si la vigencia no mira el levantamiento.
  - 29 consultas en 4 peticiones (8, 7, 7 y 7), sin saltos. Los +16,5 KB de `0190b2b` (#55) ya los absorbió la mediana.
- **Observaciones de la prueba:** Los cuatro estados salen de `docs/uso.md`, no del criterio; la Nota ya lo dice.
- **Qué hacer:** Nada
- **¿Se descarta con certeza?:** Sí.

#### Caso AC2-003 · Orden por cantidad de incidentes

- **Salud:** 100.
- **Resultado:** PASSED en los 19 commits desde `561bba1`. Antes falla contra el listado anterior de US-10 (C-5).
- **Veredicto:** Sano.
- **Por qué:**
  - El orden esperado (Bruno 3, Diego 2, Ana 1, Carla 0) no coincide con el alfabético ni con el de creación.
  - E12: con orden de creación falla.
  - 8 consultas, las mismas con 4 personas que con 1: el listado no consulta por fila.
- **Observaciones de la prueba:** No fija qué pasa en un empate. El criterio no lo pide.
- **Qué hacer:** Nada
- **¿Se descarta con certeza?:** Sí.

#### Caso AC2-004 · Dos áreas al filtrar por una

- **Salud:** 100.
- **Resultado:** PASSED en los 19 commits desde `561bba1`. Antes falla contra el listado anterior de US-10 (C-5).
- **Veredicto:** Sano.
- **Por qué:**
  - Cubre el cruce con áreas que agrega el filtro y que AC1-004 no pasa: una sola fila y exactamente 3 incidentes.
  - E12: un conteo incorrecto lo hace fallar.
  - 9 consultas constantes, igual que AC2-001.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada
- **¿Se descarta con certeza?:** Sí.

#### Caso AC2-005 · Filtros manipulados

- **Salud:** 100.
- **Resultado:** PASSED en los 19 commits desde `561bba1`. Antes falla contra el listado anterior de US-10 (C-5).
- **Veredicto:** Sano.
- **Por qué:**
  - Un área inexistente, un área `abc` y un estado inventado responden `200` y muestran a las dos personas.
  - E7 probó además un área enorme y `pagina=abc`: también `200`.
  - 23 consultas en 3 peticiones (9, 7 y 7). Los +11,8 KB de `0190b2b` ya están absorbidos.
- **Observaciones de la prueba:** Que el filtro se ignore sale de `docs/diagramas.md`. El identificador de la sanción al levantar no tiene un caso parecido, y ahí sí hay un `500` (D-3).
- **Qué hacer:** Nada
- **¿Se descarta con certeza?:** Sí.

### AC3: Aplicar una sanción desde el detalle

#### Caso AC3-001 · Aplicar una sanción desde el detalle

- **Salud:** 96 (`consultas_db` 80, `consultas_lectura` 78).
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:**
  - De 10 a 11 consultas en `287be7d`, por la comprobación de C-3 en su único `POST`.
  - Las fechas enviadas (8 al 20 de marzo) no son las que propone el formulario, así que falla si se guardan las propuestas.
  - Exige una sola sanción, con sus tres datos y sin levantar.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 10 a 11 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: el salto es una sola sentencia, identificada en E2, y la exige AC3-007.

#### Caso AC3-002 · Campos del formulario

- **Salud:** 95 (`consultas_db` 78, `consultas_lectura` 75).
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:**
  - De 9 a 10 consultas en `287be7d`, en su único `GET` (C-3).
  - Comprueba que cada etiqueta apunte a su campo con `for` e `id`, no solo que el texto exista.
- **Observaciones de la prueba:** Los textos «Desde» y «Hasta (incluido)» no los fija el criterio: si cambian, el test falla sin que haya un defecto. La Nota ya lo advierte.
- **Qué hacer:**
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 9 a 10 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: el salto es una sola sentencia, identificada en E2, y la exige AC3-007.

#### Caso AC3-003 · Motivo vacío o con espacios

- **Salud:** 95 (`consultas_db` 76, `consultas_lectura` 75).
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:**
  - De 17 a 19 consultas en `287be7d`: +1 en cada uno de sus dos `POST` (hoy 10 y 9).
  - Exige 0 sanciones guardadas y el error en el campo del motivo, en las dos respuestas.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 17 a 19 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (2 peticiones). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: son dos lecturas iguales, una por `POST`, y E2 las identifica.

#### Caso AC3-004 · Fechas no válidas

- **Salud:** 96 (`consultas_db` 80, `consultas_lectura` 79).
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Defecto real.
- **Por qué:**
  - El test pasa y su oráculo es correcto: rechaza `2027-13-45` y un término anterior al inicio, cada uno con su error.
  - E8 encontró otra fecha del mismo campo que sí rompe el sistema: `9999-12-31` responde `500` y la sanción queda guardada (D-4).
  - La salud baja solo por C-3: de 20 a 22 consultas en `287be7d`, +1 en cada uno de sus dos `POST`.
- **Observaciones de la prueba:** No prueba el extremo superior del término.
- **Qué hacer:**
  - A.1 (D-4): Etiqueta y Observación QA, prioridad Media.
  - A.2: agregar el caso AC3-008, término en la última fecha posible (C-8).
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 20 a 22 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (2 peticiones). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: D-4 se reproduce siempre con esa fecha y no con la del día anterior.

#### Caso AC3-005 · Envío repetido

- **Salud:** 97 (`consultas_db` 83, `consultas_lectura` 82).
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:**
  - De 24 a 26 consultas en `287be7d`: +1 en cada `POST` (hoy 11 y 15).
  - El segundo envío cuesta más porque la regla de cruce lo rechaza y se vuelve a dibujar la página.
  - E12: sin la regla de cruce se guardan dos sanciones y falla.
- **Observaciones de la prueba:** Los envíos son en secuencia (ADR-G-12); dos simultáneos dependen del bloqueo de `aplicar`, que se revisó solo por lectura.
- **Qué hacer:**
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 24 a 26 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (2 peticiones). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: +1 por envío, con la misma sentencia en los dos.

#### Caso AC3-006 · Aplicar sin rol de administrador

- **Salud:** 100.
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Sano.
- **Por qué:**
  - Tres `POST` de cuentas sin permiso, y Ana termina con 0 sanciones.
  - E12: si cualquier cuenta pasa por administrador, falla con «Una cuenta sin rol de administrador aplicó una sanción».
  - 6 consultas constantes: la petición se corta antes de la comprobación de C-3.
- **Observaciones de la prueba:** No mira el código de respuesta, y basta: el criterio habla de quién aplica.
- **Qué hacer:** Nada
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-007 · Cuenta que no es de solicitante

- **Salud:** 100.
- **Resultado:** PASSED en los 9 commits desde `287be7d`. De `561bba1` a `e6f50ac` (10 commits) falla con `[302, 404] == [404, 404]`. Antes, tramo anacrónico (C-5).
- **Veredicto:** Sano.
- **Por qué:**
  - Detectó un defecto real, ya corregido: se podía sancionar a una validadora por su dirección directa.
  - `287be7d` agregó la comprobación en `sanciones_de` y desde entonces las dos peticiones dan `404` (7 y 4 consultas).
  - Es el test que justifica el costo de C-3 en los otros 19.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada
- **¿Se descarta con certeza?:** Sí: el defecto anterior está corregido en `main`.

### AC4: Historial completo en el detalle

#### Caso AC4-001 · Incidentes y sanciones anteriores

- **Salud:** 95 (`consultas_db` 78, `consultas_lectura` 75).
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:**
  - De 9 a 10 consultas en `287be7d`; E2 comparó sus sentencias en `e6f50ac` y `de79529` y la única nueva es `auth_group`.
  - Exige los dos incidentes con su fecha y su pregunta, y las dos sanciones con su motivo y su periodo.
- **Observaciones de la prueba:** No exige el motivo del levantamiento en el historial. El criterio pide registrarlo (AC5), no mostrarlo.
- **Qué hacer:**
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 9 a 10 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: el salto es una sola sentencia, identificada en E2, y la exige AC3-007.

#### Caso AC4-002 · Solo el historial de la persona

- **Salud:** 95 (`consultas_db` 78, `consultas_lectura` 75).
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:**
  - De 9 a 10 consultas en `287be7d` (C-3); los datos de Bruno no agregan ninguna.
  - Comprueba primero que el incidente de Ana está, y después que faltan el incidente y la sanción de Bruno.
  - E12: con un historial que mezcla a todos, falla.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 9 a 10 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: el salto es una sola sentencia, identificada en E2, y la exige AC3-007.

#### Caso AC4-003 · Historial largo y antiguo

- **Salud:** 95 (`consultas_db` 78, `consultas_lectura` 75).
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:**
  - De 9 a 10 consultas en `287be7d`, las mismas con 26 incidentes que con 2 en AC4-001: no hay una consulta por evento.
  - E12: un historial cortado en 25 lo hace fallar.
  - Su pico de memoria (762 KB) es mayor que el de AC4-001 (411 KB) por los 26 eventos, y no crece entre commits.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 9 a 10 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: el salto es una sola sentencia, identificada en E2, y la exige AC3-007.

#### Caso AC4-004 · Textos con HTML

- **Salud:** 95 (`consultas_db` 78, `consultas_lectura` 75).
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:**
  - De 9 a 10 consultas en `287be7d` (C-3).
  - Mira las dos caras: el HTML no contiene el `<script>` sin escapar y el texto visible sí lo muestra. No pasa si el dato simplemente no aparece.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 9 a 10 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: el salto es una sola sentencia, identificada en E2, y la exige AC3-007.

#### Caso AC4-005 · Detalle sin rol de administrador

- **Salud:** 100.
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Sano.
- **Por qué:**
  - Ninguna de las tres respuestas es `200` ni contiene el motivo de la sanción.
  - E12: si cualquier cuenta pasa por administrador, falla.
  - 6 consultas constantes: el permiso se revisa antes de cargar a la persona.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada
- **¿Se descarta con certeza?:** Sí.

### AC5: Levantar una sanción antes de tiempo

#### Caso AC5-001 · Levantar con motivo

- **Salud:** 95 (`consultas_db` 78, `consultas_lectura` 75). Duplicadas: 1, constante.
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Defecto real.
- **Por qué:**
  - El criterio se cumple: la sanción sigue guardada, levantada y con su motivo.
  - La petición lee dos veces la cuenta de Ana desde `561bba1` (R-1). E11 lo reproduce y la corrección baja de 10 a 9 consultas.
  - La salud no baja por R-1, que es constante, sino por C-3: de 9 a 10 consultas en `287be7d`.
- **Observaciones de la prueba:** Prueba el levantamiento desde el detalle. El listado también lo ofrece y no tiene caso.
- **Qué hacer:**
  - A.1 (R-1): Etiqueta y Observación QA, prioridad Baja.
  - A.2: agregar los casos AC5-006 y AC5-007, levantar desde el listado con rol y sin rol (C-8).
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 9 a 10 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: la lectura repetida se ve en E1 y desaparece con la corrección.

#### Caso AC5-002 · Volver a pedir tras el levantamiento

- **Salud:** 85 (`consultas_db` 70, `consultas_lectura` 67, `memoria_peak_mb` 40, `memoria_final_mb` 76). Duplicadas: 4. Con el ajuste, 98.
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:**
  - De 26 a 31 consultas y de 23 a 28 lecturas: 4 de los 5 saltos son del formulario de otras historias (C-1) y 1 es de US-12 (`287be7d`).
  - La memoria sube +98,8 KB de pico y +23,7 KB al final en `7770bef` (#65, bloques por área), su único salto persistente sobre la tolerancia.
  - Hoy el levantamiento hace 10 consultas y el formulario 21.
  - De las 4 duplicadas, 1 es R-1 y 3 son del formulario: la sanción leída dos veces y `Parametros`.
  - E12: si la vigencia ignora el levantamiento, falla.
- **Observaciones de la prueba:** Depende del formulario de US-02 a propósito: es la forma de ver que la sanción quedó sin efecto.
- **Qué hacer:**
  - A.4: `consultas_db:sum_80`, porque 4 de las 5 consultas nuevas son ajenas (80 %).
  - A.4: `consultas_lectura:sum_80`, porque 4 de las 5 lecturas nuevas son ajenas (80 %).
  - A.4: `memoria_peak_mb:sum_90`, porque el único salto persistente sobre la tolerancia (+98,8 KB) es de `7770bef` (100 %, tope 90).
  - A.4: `memoria_final_mb:sum_90`, porque el único salto persistente sobre la tolerancia (+23,7 KB) es de `7770bef` (100 %, tope 90).
  - A.4: Nota «Ajuste de salud: el caso abre `/solicitar/`, que creció con `d7a12ff`, `7770bef`, `5f55e1f` y `758fc2d` (otras historias): 4 de 5 consultas y lecturas, y toda la subida de memoria. La consulta de `287be7d` es de US-12 y sigue restando. Quitar cada ajuste cuando su métrica dé 100 sin él.».
- **¿Se descarta con certeza?:** Sí: cada salto tiene su commit y su sentencia.

#### Caso AC5-003 · Levantar sin motivo

- **Salud:** 94 (`consultas_db` 70, `consultas_lectura` 69).
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Defecto real.
- **Por qué:**
  - El test pasa: con el motivo vacío y con espacios, la sanción sigue sin levantar y aparece el aviso.
  - El mismo formulario tiene otro campo sin validar: con `sancion=abc` o vacía responde `500` (D-3, E7).
  - La salud baja por C-3: de 27 a 31 consultas en `287be7d`. Son +4 porque sigue las redirecciones y hace 4 peticiones al detalle (6, 10, 6 y 9).
- **Observaciones de la prueba:** Solo manipula el motivo, no el identificador de la sanción.
- **Qué hacer:**
  - A.1 (D-3): Etiqueta y Observación QA, prioridad Media.
  - A.2: agregar el caso AC5-008, identificador de sanción manipulado (C-8).
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 27 a 31 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (4 peticiones). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: D-3 se reproduce siempre, en las dos rutas.

#### Caso AC5-004 · Segundo levantamiento

- **Salud:** 93 (`consultas_db` 67, `consultas_lectura` 60).
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:**
  - De 6 a 7 consultas en `287be7d`. Es la misma lectura de C-3, pero pesa más porque es la petición más corta del grupo.
  - Exige que queden el motivo y el nombre de Olga, los del primer levantamiento.
  - E12: si la vigencia ignora el levantamiento, falla.
- **Observaciones de la prueba:** Las dos acciones van en secuencia (ADR-G-12).
- **Qué hacer:**
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 6 a 7 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: el salto es una sola sentencia, identificada en E2, y la exige AC3-007.

#### Caso AC5-005 · Levantar sin rol de administrador

- **Salud:** 100.
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Sano.
- **Por qué:**
  - Tres `POST` sin permiso al detalle, y la sanción sigue sin levantar.
  - E12: si cualquier cuenta pasa por administrador, falla con «Una cuenta sin rol de administrador levantó la sanción».
  - 6 consultas constantes.
- **Observaciones de la prueba:** No cubre la ruta del listado, que también levanta (AC5-007, propuesto en AC5-001).
- **Qué hacer:** Nada
- **¿Se descarta con certeza?:** Sí.

### AC6: Registro del administrador, la fecha y la hora

#### Caso AC6-001 · Registro de la aplicación

- **Salud:** 96 (`consultas_db` 80, `consultas_lectura` 78).
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:**
  - De 10 a 11 consultas en `287be7d`, en el mismo `POST` que AC3-001 (C-3).
  - Compara a Olga y la fecha y hora exactas (15:00 de Chile) con lo guardado en la base.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 10 a 11 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: el salto es una sola sentencia, identificada en E2, y la exige AC3-007.

#### Caso AC6-002 · Registro del levantamiento

- **Salud:** 95 (`consultas_db` 78, `consultas_lectura` 75). Duplicadas: 1, constante.
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:**
  - De 9 a 10 consultas en `287be7d` (C-3).
  - La sanción se aplica 5 días antes, así que la hora del levantamiento no se puede confundir con la de la aplicación.
  - Su duplicada es R-1, que se informa en AC5-001.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 9 a 10 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: el salto es de C-3, y la duplicada no baja la salud.

#### Caso AC6-003 · Aplica un administrador y levanta otro

- **Salud:** 95 (`consultas_db` 78, `consultas_lectura` 75). Duplicadas: 1, constante.
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:**
  - De 9 a 10 consultas en `287be7d`, en el `POST` de Pedro. El de Olga está en el Setup y no se mide.
  - Comprueba los cuatro datos: quién y cuándo, en la aplicación y en el levantamiento.
  - Es uno de los dos tests sin el pico de memoria de C-4 por hacer una petición en el Setup.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 9 a 10 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: el salto es de C-3; R-1 se informa en AC5-001.

#### Caso AC6-004 · Registro en hora de Chile

- **Salud:** 96 (`consultas_db` 79, `consultas_lectura` 76).
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:**
  - De 19 a 21 consultas en `287be7d`: +1 en el `POST` (11) y +1 en el `GET` (10).
  - A las 23:30 de Chile ya es 11 de marzo en UTC: el historial tiene que decir 10/03/2027 y 23:30.
- **Observaciones de la prueba:** El `GET` es la forma de leer lo que se muestra, que es lo que el caso prueba.
- **Qué hacer:**
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 19 a 21 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (2 peticiones). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: +1 por petición, con la misma sentencia.

#### Caso AC6-005 · Registro desde `/admin/`

- **Salud:** 80 (`consultas_db` 0, `consultas_lectura` 0). Duplicadas: 3. Con el ajuste, 96.
- **Resultado:** PASSED en los 30 commits desde `2865189`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:**
  - De 8 a 14 consultas y de 6 a 12 lecturas: +1 en `561bba1` (revisión de cruce, de US-12) y +5 en `63c714a` (bloqueo de la cuenta, de US-10; C-2).
  - Las 3 duplicadas llegan también en `63c714a`.
  - Los saltos de memoria de `29a9106` (+16,7 KB) y `2aa7fc9` (+19,7 KB) ya están absorbidos.
  - El registro es correcto: queda el superusuario, con la fecha y la hora.
- **Observaciones de la prueba:** Prueba el alta, no la edición: en `/admin/` se puede acortar o reasignar una sanción sin registro (C-7).
- **Qué hacer:**
  - A.4: `consultas_db:sum_80`, porque 5 de las 6 consultas nuevas son de `63c714a` (83 %, redondeado a 80).
  - A.4: `consultas_lectura:sum_80`, porque 5 de las 6 lecturas nuevas son de `63c714a` (83 %, redondeado a 80).
  - A.4: Nota «Ajuste de salud: `63c714a` (auditoría de US-10) agrega 5 de las 6 consultas y lecturas nuevas, para bloquear la cuenta y volver a validar al guardar en `/admin/`. La de `561bba1` es de US-12 y sigue restando. Quitar cada ajuste cuando su métrica dé 100 sin él.».
  - A.5: ADR-12-02 nuevo, editar una sanción existente en `/admin/` (C-7).
- **¿Se descarta con certeza?:** Sí: las 5 sentencias están identificadas en E2.

### AC7: Notificación al sancionado

#### Caso AC7-001 · Aviso con motivo y periodo

- **Salud:** 96 (`consultas_db` 80, `consultas_lectura` 78).
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Defecto real.
- **Por qué:**
  - El test pasa: sale un único correo, a Ana, con el motivo, el periodo y el día de término.
  - Con el correo caído, la misma acción responde `500` y deja la sanción guardada (D-2, E5).
  - La salud baja por C-3: de 10 a 11 consultas en `287be7d`.
- **Observaciones de la prueba:** Solo prueba el envío con el correo funcionando.
- **Qué hacer:**
  - A.1 (D-2): Etiqueta y Observación QA, prioridad Media.
  - A.2: agregar el caso AC7-004, correo caído (C-8).
  - A.6: el mismo fallo en los tres avisos de `src/solicitudes/services.py` (C-9).
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 10 a 11 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: E5 lo reproduce, y con la corrección desaparece.

#### Caso AC7-002 · Aplicación rechazada sin aviso

- **Salud:** 95 (`consultas_db` 78, `consultas_lectura` 75).
- **Resultado:** PASSED en los 19 commits desde `561bba1`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:**
  - De 9 a 10 consultas en `287be7d`, en un `POST` que vuelve a dibujar el formulario (C-3).
  - Comprueba primero que no se guardó la sanción, y después que no hay correos.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: Nota sin ajuste: «Costo explicado: las consultas suben de 9 a 10 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.».
- **¿Se descarta con certeza?:** Sí: el salto es una sola sentencia, identificada en E2, y la exige AC3-007.

#### Caso AC7-003 · Aviso de una sanción creada en `/admin/`

- **Salud:** 0 (ningún PASSED).
- **Resultado:** FAILED en los 30 commits desde `2865189`, siempre con «La sanción creada en /admin/ no avisa a la persona». Antes, tramo anacrónico (C-5).
- **Veredicto:** Defecto real.
- **Por qué:**
  - Falla en el oráculo, no en la preparación: la sanción sí se guarda y el correo no sale.
  - `SancionAdmin.save_model` guarda sin pasar por `aplicar`, que es quien avisa (D-1).
  - E3 lo reproduce fuera de pytest y confirma la corrección.
- **Observaciones de la prueba:** Su 0 es real y debe seguir en la salud global: no lleva `sin_implementacion` ni `posible_falso_positivo`.
- **Qué hacer:**
  - A.1 (D-1): Etiqueta y Observación QA, prioridad Media.
- **¿Se descarta con certeza?:** Sí: es un defecto, confirmado por el test, el código y E3.

### AC8: Incidentes y duración que gatillan una sanción

#### Caso AC8-001 · Sanción automática al llegar al umbral

- **Salud:** 0 en el informe; `S/IMPL` con la etiqueta propuesta.
- **Resultado:** SKIPPED en los 29 commits desde `0036d3b` («Pendiente de implementación»). Sus FAILED anteriores son errores del Setup por módulos que no existían.
- **Veredicto:** No implementado.
- **Por qué:**
  - No hay ninguna sanción automática en `main`. E12: sin el `skip`, el Setup y el check-out funcionan y falla porque Ana no tiene sanciones.
  - El número (3) y la duración (30 días) son supuestos del caso: ADR-12-01 sigue Propuesto.
- **Observaciones de la prueba:** Supone que sanciona el sistema. La opción 2 de ADR-12-01, la que prefiere QA, obligaría a reescribirlo.
- **Qué hacer:**
  - `sin_implementacion`
  - A.4: Nota «Depende de ADR-12-01.».
  - A.2: agregar `@pytest.mark.decision_pendiente` sin quitar el `pytest.skip`, y quitar de la Nota «Cuando exista un ADR, el caso pasa a `decision_pendiente`.» (C-6).
  - A.5: agregar la evidencia de E12 a ADR-12-01 (C-6).
- **¿Se descarta con certeza?:** Sí: la función no existe.

#### Caso AC8-002 · Sin sanción bajo el umbral

- **Salud:** 0 en el informe; `S/IMPL` con la etiqueta propuesta.
- **Resultado:** SKIPPED en los 29 commits desde `0036d3b`. Sus FAILED anteriores (`configuracion.models`, `Rol`, `solicitudes.models`, `fecha`, `uso.checkout.services`) son del Setup.
- **Veredicto:** No implementado.
- **Por qué:**
  - Prueba el lado de abajo de una regla que no existe.
  - E12: sin el `skip` pasa, pero solo porque hoy nada sanciona automáticamente. Activarlo sin AC8-001 sería un falso positivo del resultado.
- **Observaciones de la prueba:** Solo tiene valor junto con AC8-001: conviene activar los dos a la vez.
- **Qué hacer:**
  - `sin_implementacion`
  - A.4: Nota «Depende de ADR-12-01.».
  - A.2: agregar `@pytest.mark.decision_pendiente` sin quitar el `pytest.skip` (C-6).
- **¿Se descarta con certeza?:** Sí: la función no existe.

---

## 7. Salud global recalculada

Calculada con la reimplementación M1 sobre el mismo CSV:

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (sin correcciones) | 38 | 89 |
| Reproducción M1 | 38 | 88,92: igual en los 38 tests; el informe redondea |
| Previsión tras el consumo: `sin_implementacion` en AC8-001 y AC8-002; `sum_80` y `sum_90` en AC5-002; `sum_80` en AC6-005 | 36 | **94,67** |
| Sin C-1: los saltos ajenos quitados commit a commit en AC5-002, sin ajustes | 36 | 94,22 |
| Y sin C-2: lo mismo en AC6-005 | 36 | **94,78** |

Las filas de C-1 y C-2 parten también de 36 tests; sin quitar nada, esos 36 dan 93,86. Si además se absorbe el costo de C-3, como ocurrirá con dos commits más, la salud sería 97,22 y solo AC7-003 quedaría bajo 100.

Tests que siguen bajo 100 en el último escenario:

| Test | Salud | Causa restante |
| --- | --- | --- |
| AC7-003 | 0 | D-1, defecto real |
| AC5-004 | 93 | C-3 (V) |
| AC5-003 | 94 | C-3 (V), 4 peticiones |
| AC3-002, AC3-003, AC4-001, AC4-002, AC4-003, AC4-004, AC5-001, AC6-002, AC6-003, AC7-002 | 95 | C-3 (V) |
| AC3-001, AC3-004, AC6-001, AC6-004, AC7-001 | 96 | C-3 (V) |
| AC3-005 | 97 | C-3 (V) |
| AC5-002 | 98 | C-3 (V), en el levantamiento |

**Lo que esto dice de la herramienta.**

- B: evidencia para P-1 (un test de control vacío por commit). El pico de C-4 mide lo mismo, unos 1,88 MB, en 32 tests que hacen cosas distintas, y falta en los que ya hicieron una petición en el Setup. Un test de control lo mostraría como parte del proceso y no de la historia.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Destino | Prioridad |
| --- | --- | --- | --- | --- | --- |
| 1 | Aplicar una sanción no debe responder 500 si falla el correo | Observación QA en AC7-001; `src/personas/services.py`, `aplicar` | D-2 | A.1 | Media |
| 2 | Avisar también de las sanciones creadas en `/admin/` | Observación QA en AC7-003; `src/personas/admin.py`, `SancionAdmin.save_model` | D-1 | A.1 | Media |
| 3 | Rechazar un término sin día siguiente | Observación QA en AC3-004; `src/personas/models.py`, `Sancion.clean` | D-4 | A.1 | Media |
| 4 | Responder 404 a un identificador de sanción que no es un número | Observación QA en AC5-003; `src/uso/views.py`, `_levantar` | D-3 | A.1 | Media |
| 5 | Corregir los otros tres avisos que fallan igual que D-2 | Informe rezagado; `src/solicitudes/services.py`, `liberar`, `_avisar_resolucion` y `_avisar_cancelacion` | C-9 | A.6 | Alta |
| 6 | Etiqueta `sin_implementacion` | `us-12-…md`, AC8-001 y AC8-002 | Dos ceros que no miden código | `sin_implementacion` | Alta |
| 7 | Casos nuevos AC3-008, AC5-008 y AC7-004 | `us-12-…md` y `test_historial_de_sanciones_administrador.py` | C-8: D-2, D-3 y D-4 sin test | A.2 | Alta |
| 8 | Ajustes y Notas `Ajuste de salud:` | `us-12-…md`, AC5-002 y AC6-005 | C-1 y C-2 | A.4 | Media |
| 9 | ADR-12-02, editar una sanción existente en `/admin/` | `docs/adr/adr-us-12-historial-de-sanciones-administrador.md` | C-7 | A.5 | Media |
| 10 | Casos nuevos AC5-006 y AC5-007, levantar desde el listado | `us-12-…md` y su `.py` | C-8 | A.2 | Media |
| 11 | Notas `Depende de ADR-12-01.` | `us-12-…md`, AC8-001 y AC8-002 | C-6 | A.4 | Media |
| 12 | Evidencia de E12 en ADR-12-01 | `docs/adr/adr-us-12-historial-de-sanciones-administrador.md` | C-6 | A.5 | Baja |
| 13 | Marca `decision_pendiente` en AC8 y limpieza de su Nota | `us-12-…md` y su `.py`, AC8-001 y AC8-002 | C-6 | A.2 | Baja |
| 14 | Caso nuevo AC2-006, filtros combinados | `us-12-…md` y su `.py` | C-8 | A.2 | Baja |
| 15 | Notas `Costo explicado:` | `us-12-…md`, los 18 tests de C-3 sin AC5-002 | C-3 | A.4 | Baja |
| 16 | No leer dos veces la cuenta al levantar | Observación QA en AC5-001; `src/uso/views.py`, `_levantar` | R-1 | A.1 | Baja |
| 17 | Evidencia del pico de 1,88 MB para P-1 | `../qa-metricas/docs/pendientes-calculo-de-salud.md` | C-4 | B | Baja |

---

## 9. Referencias

- Documentos del ciclo QA:
  - `docs/tests/qa-1-escribir-casos-de-prueba.md`: tabla de la etapa 4 (`decision_pendiente`).
  - `docs/tests/qa-2-medir-y-generar-el-informe.md`: 1.2, 2.2, 5.3 a 5.6.
  - `docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`: secciones 6 a 13.
  - `docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`: consumo de este informe.
  - `docs/tests/qa-5-trabajo-entre-ciclos.md`: 5.1 a 5.4.
- Decisiones:
  - ADR-12-01 (Propuesto): incidentes y duración que gatillan una sanción (C-6).
  - ADR-G-12: acciones concurrentes probadas en secuencia (AC3-005, AC5-004).
  - ADR-G-05, ADR-G-23 y ADR-G-24: revisados; no cambian los casos de US-12.
- Otros informes de `de79529`: `informe_us-10_de79529_conclusiones.md` (R-1, la sanción leída dos veces en el formulario) e `informe_us-11_de79529_conclusiones.md` (el pico de C-4).
- Documentación del producto: `docs/uso.md` (Sanciones; Superusuario y panel de Django) y `docs/diagramas.md` (historial de sanciones e incidentes).
- Commits de `main` citados:
  - US-12 y su auditoría: `561bba1` (#53), `287be7d` (#61).
  - US-10 y su auditoría: `2865189` (#42), `63c714a` (#60).
  - Otras historias: `0036d3b` (sin PR, «Primer borrador»), `29a9106` (#45), `72ac1e6` (#50), `2aa7fc9` (#51), `be6edc7` (#52), `d7a12ff` (#54), `0190b2b` (#55), `e6f50ac` (#62), `7770bef` (#65), `5f55e1f` (#68), `758fc2d` (#69), `de79529` (#70).
  - Solo en E2: `50acfac` (#59), `eed76db` (#64), `0ee34aa` (#67).
- Herramienta: `../qa-metricas/src/domain.js`, `../qa-metricas/config.json` y `../qa-metricas/docs/pendientes-calculo-de-salud.md` (P-1).
