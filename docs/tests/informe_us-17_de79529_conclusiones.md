# Conclusiones del cruce: informe US-17 (de79529) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-24 |
| Rama | `fix/casos-prueba` (sobre `main` en `de79529`) |
| Informe analizado | `docs/tests/informe_us-17_de79529.md` (31 tests, 66 commits, salud global 70/100, 0 excluidos por etiqueta) |
| Datos crudos | `docs/tests/1-us-17.csv` (8 537 líneas, 20 columnas) |
| Casos documentados | `docs/tests/us-17-restringir-bloques.md` |
| Implementación de las pruebas | `src/agenda/tests/test_restringir_bloques.py` |
| Código revisado (solo lectura) | `src/agenda/models.py`, `services.py`, `forms.py`, `views.py`, `admin.py` y `templates/agenda/_calendario.html`; `src/solicitudes/validacion.py`, `services.py` (`liberar`, `obtener_bloques_dia_para_usuario`), `views.py` (paso 1), `calendar.py` y las plantillas `_validacion.html` y `solicitar.html`; `src/uso/templates/uso/bloques.html`; `src/conftest.py`; `src/utiles_pruebas.py`; `docs/uso.md` |
| Motor de salud revisado | `../qa-metricas`: `src/domain.js` y `config.json` |
| Heredado del ciclo anterior | 0 Observaciones QA; 0 Notas `Ajuste de salud:`, 0 `Posible falso positivo:`, 0 `Costo explicado:`, 0 `Depende de ADR` |
| Supuestos | 1. `<hash7>` = `de79529`: coincide con el nombre del informe, con su «Último commit» y con el último commit del CSV. 2. En los N, la subida se cuenta desde el objetivo hasta el último valor, y de un salto que cruza el objetivo solo cuenta la parte que queda por encima. 3. Las reproducciones corrieron en procesos simultáneos (hasta 6), cada uno con su base en memoria, dentro de un solo turno del `flock`. El prompt (3.1) pide un proceso a la vez. No afecta los resultados, y los N usan el CSV. 4. «Aparecer distinguidos» (AC2) se lee de forma literal, como en la Nota de AC2-003, hasta que se decida ADR-17-01. 5. El límite de un año para el término de un bloqueo (D-5) es una propuesta: ningún documento fija uno |

Este documento es la única salida del pipeline 3. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta: cada hallazgo lleva su destino y lo aplica el pipeline 4 (`docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`).

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-9)
5. Defectos reales (D-1 a D-7) y observaciones reales menores (R-1 a R-4)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-17? Un **falso positivo de salud** es una métrica baja que no se debe a US-17: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Los veredictos y los destinos son los del pipeline 3 del ciclo QA (`docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, sección 10). Cada punto de «Qué hacer» empieza con su destino: A.1 Observación QA, A.2 corrección por código, A.3 `posible_falso_positivo`, A.4 Nota y ajuste de salud, A.5 ADR, A.6 informe rezagado, B pendientes de la herramienta.

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n, con su tipo: FP, X, V, documental u operativo) y cada test las cita. Los defectos reales son D-n y las observaciones reales menores R-n (sección 5).

---

## 2. Resumen

1. **De los 31 tests, 1 está sano, 19 tienen el resultado real y la salud baja por causas ajenas, y 11 tienen un hallazgo real.** El sano es AC1-009. No hay tests sin implementar ni marcados como posible falso positivo.
2. **Hay siete defectos reales, todos de prioridad Media, y solo dos los detecta un test.**
   - D-1 (AC2-002): el panel del validador no marca el bloque bloqueado. Es una regresión de `8d11c4c`.
   - D-2 (AC2-003): el solicitante no ve el bloque bloqueado entre los del día. Depende de un ADR.
   - D-3 (AC4-003): si un correo falla, bloquear responde `500`, las reservas quedan canceladas y los avisos siguientes no salen.
   - D-4 (AC7-001): el solicitante no lee el motivo a partir del noveno bloqueo vigente.
   - D-5 (AC1-006) y D-6 (AC6-003): `500` con el término `9999-12-31` y con un identificador de bloqueo que no es un número.
   - D-7 (AC1-005): se acepta un cuarto motivo, «fuera de jornada».
   - Los siete se reprodujeron fuera de pytest (E2 a E5).
3. **La mayor causa de salud baja es `7770bef` (#65, bloques por área de US-05), y no hay ninguna regresión de costo de US-17.** Agrega de 1 a 4 consultas por test y, en la mayoría, 100 KB o más de pico (C-1). US-17 aporta una parte: al bloquear, el formulario lee la jornada una segunda vez (R-1).
4. **Salud global: 70 en la herramienta, 70,19 en la reproducción M1 (igual en los 31 tests) y 83,35 prevista tras el consumo.** Sin los artefactos demostrables queda en 90,97. Lo que falta para 100 son sobre todo D-1 y D-2, que entran con 0: los otros 29 tests promedian 97,24.
5. **Cuatro tests pasaron 26 commits sin probar nada.** AC1-005, AC1-006, AC5-002 y AC6-003 no revisan el código HTTP, y entre `dc057b4` y `e61af05` recibían una redirección al ingreso (C-4). Hoy su resultado es real. De 20 errores introducidos a propósito, la suite detecta 14, y con las correcciones A.2 detecta los 20 (E6).
6. **AC2-002 no puede pasar aunque se corrija D-1.** Su ayuda `_en_panel` busca la marca por fecha, y el caso exige que un bloque esté marcado y otro del mismo día no (C-7). Hay que corregir la ayuda junto con el código.
7. **Nada heredado y sin riesgos operativos.** El CSV no tiene filas ajenas a la medición y la comprobación de integridad dio 293 de 293 archivos iguales.

---

## 3. Método y pruebas realizadas

Las reproducciones E corren en scripts Django propios, fuera de pytest, con SQLite en memoria, salvo E7, que usa pytest en copias.

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación en Python del cálculo de `domain.js` con `config.json` | Los 31 tests dan la misma salud que el informe. La global da 70,19 |
| M2 | Serie por commit de consultas, tiempo y memoria, con el commit de cada salto | Saltos en `2aa7fc9` (C-2), `7770bef` (C-1) y las páginas de US-02 (C-3). Pico transitorio de 1,88 MB (C-5) |
| M3 | Tramos de resultado por commit con su mensaje de error | Hasta `fb76168` fallan todos por colección o imports (C-6). La funcionalidad llega en `dc057b4`. Ningún test vuelve a fallar después de pasar |
| M4 | Ruido de memoria: 331 pares de fila medida y fila copiada del mismo commit | Pico: mediana 0,35 KB, p90 1,33, máximo 4,43. Final: mediana 0,36, p90 1,33, máximo 3,97. Ninguno supera los 8 KB de tolerancia |
| M5 | Lectura de los 31 casos, las 31 funciones y su código; script de correspondencia de qa-2, 5.4 | 31 casos, 0 problemas de correspondencia. Observaciones en la sección 6 |
| E1 | Las funciones de prueba con un `fases` propio en 17 commits, de `dc057b4` a `de79529` | 360 comparaciones de consultas y resultado con el CSV, 0 diferencias. Da las sentencias de cada salto |
| E2 | Datos del panel del validador en `9e699cd`, `09db5d1`, `8d11c4c` y `de79529`, con un bloque y con un día bloqueado | Los dos primeros nombran el bloque bloqueado con su razón. Desde `8d11c4c` el bloque desaparece de `dias` y `dias_bloqueados` queda vacío. El día completo sí se informa (D-1) |
| E3 | Paso 1 y bloques del día del solicitante, con 1, 2 y 9 bloqueos | El bloque bloqueado no aparece (D-2). Con 9 bloqueos, la lista muestra 8 y no menciona el noveno, ni siquiera en su mes (D-4) |
| E4 | `POST` de bloqueo y levantamiento con entradas de borde o manipuladas | `motivo=jornada` se registra (D-7). Término `9999-12-31`: `500` tras 6 s; `9999-12-30`: `200` tras 15 s (D-5). `bloqueo=abc` o vacío: `500` (D-6). Fecha pasada, sábado, bloque de otro día y rango invertido se rechazan con su mensaje. Con un bloqueo superpuesto, el aviso de levantar no lo menciona (R-4). Con una reserva aprobada y una pendiente, advierte las dos y, al confirmar, cancela una y rechaza la otra, con un correo a cada persona que dice el motivo |
| E5 | Confirmar un bloqueo con dos reservas afectadas y el primer correo fallando, con un commit real, en `2aa7fc9`, `de79529` y una copia corregida | En los dos commits: `500`, bloqueo guardado, dos reservas canceladas y 0 correos. Con la corrección: `200` y el segundo recibe el suyo (D-3) |
| E6 | 20 errores introducidos a propósito, uno por copia, con la suite original y con las correcciones A.2 | La original detecta 14 y la corregida, los 20 (C-8). Sin errores introducidos, las dos dan el mismo resultado |
| E7 | Correcciones de D-1, D-4 a D-7 y R-2 en copias, con las suites de US-02, US-04, US-05, US-07, US-14 y US-17 | En US-17 pasan AC2-002 (con la ayuda corregida) y los casos nuevos, y solo queda AC2-003. En las otras cinco fallan los mismos tests con y sin las correcciones |
| E8 | Memoria y consultas de 11 tests en `eed76db`, `7770bef` y `7770bef` sin las áreas en la lectura repetida | Separa la parte propia de C-1: 1 de cada 2 consultas nuevas y entre 62 y 74 KB del pico por cada `POST` de bloqueo. La memoria final no cambia |
| E9 | Las correcciones A.2 de C-4 en los 17 commits de E1 | Los cuatro tests fallan de `dc057b4` a `e61af05` y pasan desde `2aa7fc9` |
| E10 | Vista mensual y semanal con 0, 1, 3 y 5 bloqueos | La mensual hace 7, 8, 10 y 12 consultas; la semanal, siempre 11 (R-2) |
| P1 | Suite `-m us17`, 3 veces | Las 3 veces: 29 pasan y fallan AC2-002 y AC2-003, con los mismos mensajes que la última columna del informe |

Límites del método:

- Las reproducciones usan SQLite y Python 3.12; la herramienta usa PostgreSQL. Las consultas coinciden.
- No se probaron dos administradores bloqueando a la vez: SQLite no reproduce los bloqueos de fila de PostgreSQL.
- E8 da la parte propia del pico con mediciones de SQLite. El tamaño total del salto coincide con el CSV, salvo en AC1-001 (252 KB frente a 171). Por eso su N se apoya también en AC1-004, que hace la misma petición.
- Los 20 errores de E6 son una muestra: no prueban que los oráculos detecten cualquier otro.
- La fecha de inicio de D-4, D-5, D-6, R-1, R-2 y R-3 (`dc057b4`) se afirma por lectura del código de ese commit.

---

## 4. Causas transversales

### C-1. Las áreas de cada bloque se leen con la jornada desde `7770bef` (X)

**Qué pasa.** `7770bef` (#65, US-05) agregó `prefetch_related("areas")` a las lecturas de la jornada (`plantilla_semanal` y `jornada`, en `src/agenda/models.py`). Cada lectura cuesta una consulta y entre 65 y 100 KB más. Solo 6 commits lo incluyen, así que la mediana sigue en el nivel anterior. En los tests que pasan desde `2aa7fc9` hacen falta 10 commits más para que lo absorba.

**Tests afectados.** Los 24 de la tabla. En AC1-005, AC1-006, AC5-002 y AC6-003 se suma a C-4.

**Evidencia.** Consultas nuevas en `7770bef`:

| Consultas | Tests | De US-17 (R-1) |
| --- | --- | --- |
| +1 | AC1-002, AC1-006, AC3-002, AC5-002, AC7-001, AC7-002, AC7-003 | 0 |
| +2 | AC1-005, AC5-001, AC6-002, AC6-003 | 0 |
| +2 | AC1-001, AC1-003, AC1-004, AC4-001, AC4-002, AC4-004, AC6-004 | 1 |
| +3 | AC2-001, AC2-005, AC3-001 | 0 |
| +3 | AC6-001 | 1 |
| +4 | AC1-007, AC4-003 | 2 |

La parte de US-17 es la segunda lectura de la jornada que hace `BloqueoForm.clean`. En la vista semanal, una de las 3 es la lectura repetida que ya describe R-1 de US-04.

**Cómo comprobarlo.** `git diff 7770bef^1 7770bef -- src/agenda/models.py`, y contar las consultas de `agenda_bloque_areas` en un `POST` a `/configuracion/bloqueos/`.

**Destino.** A.4: ajuste por la parte ajena en cada test. La parte de R-1 no se descuenta.

### C-2. La lectura del rol de US-08 en cada petición con sesión (X)

**Qué pasa.** `2aa7fc9` (#51) decide el acceso por el rol y no por `is_staff`, con una consulta a `auth_group` por petición. `fe9d8f1` (#58) agregó otra en la resolución del validador.

**Tests afectados.** AC1-008 y AC5-003 (de 4 a 6 consultas: el solicitante y el validador), y AC3-003 (de 8 a 9).

**Evidencia.** E1: las sentencias nuevas son solo las de `auth_group`. AC1-008 y AC5-003 no llegan a ejecutar código de US-17.

**Cómo comprobarlo.** `git diff 2aa7fc9^1 2aa7fc9 -- src/agenda/views.py src/personas`.

**Destino.** A.4: `sum_90` en `consultas_db` y `consultas_lectura` de los tres. En AC1-008 y AC5-003 la mediana lo absorbe en 6 commits más.

### C-3. Páginas de US-02 y página base medidas en la Ejecución (X)

**Qué pasa.** AC3 y AC7 se prueban a través del asistente de US-02, que creció con otras historias. AC2-004 abre `/apoyo/`, que hereda la página base.

**Tests afectados.** AC3-001, AC3-002, AC5-001, AC7-001, AC7-002, AC7-003 y AC2-004.

**Evidencia.** Sobre el objetivo de cada uno:

| Commit | Historia | Efecto |
| --- | --- | --- |
| `d7a12ff` (#54) | US-02 | +1 consulta en AC3-001 y AC7. En AC3-002 baja de 18 a 8 y fija su mínimo especial |
| `5f55e1f` (#68) | US-02 | +1 consulta en AC3-001 y AC7 |
| `758fc2d` (#69) | US-04 | Lecturas de `Parametros`: +3 en AC3-001, +2 en AC3-002, +1 en AC5-001 y AC7 |
| `e61af05` (#49) | Identidad visual | +10,5 KB de pico y +11,4 KB finales en AC2-004; +10,5 y +11,2 KB finales en AC7-001 y AC7-002 |

En AC2-004 el objetivo de memoria es un mínimo especial que fijó `8d11c4c` (−109,7 KB de pico).

**Cómo comprobarlo.** Script 12.1 de qa-3 con `consultas_db` y `memoria_peak_mb`.

**Destino.** A.4 en los siete.

### C-4. Cuatro tests pasaban con una redirección al ingreso (FP)

**Qué pasa.** De `dc057b4` a `e61af05` el panel exigía `is_staff`, y el administrador de las pruebas solo tiene el rol. Todas sus peticiones recibían `302`. Los tests que revisan el `200` fallaron. Estos cuatro solo revisan que no haya confirmación y que la base no cambie, y pasaron 26 commits sin llegar a la vista. Ese tramo barato fija un objetivo que la petición real no puede cumplir.

**Tests afectados.** AC1-005, AC1-006, AC5-002 y AC6-003.

**Evidencia.**

| Test | Consultas con `302` | Desde `2aa7fc9` | Último | Salud | Salud contada desde `2aa7fc9` |
| --- | --- | --- | --- | --- | --- |
| AC1-005 | 4 | 16 | 18 | 50 | 76 |
| AC1-006 | 2 | 6 | 7 | 50 | 76 |
| AC5-002 | 2 | 8 | 9 | 40 | 77 |
| AC6-003 | 4 | 14 | 16 | 50 | 74 |

Con las correcciones, los cuatro fallan en ese tramo (E9). E6 muestra el mismo hueco hoy: si los errores del formulario dejan de mostrarse, ningún test original lo detecta.

**Cómo comprobarlo.** Script 12.2 de qa-3 sobre AC1-001 (`assert 302 == 200` en el mismo tramo) y AC1-005 (PASSED).

**Destino.** A.2 en los cuatro: exigir el `200` y el mensaje de error visible (textos en la sección 6). No llevan ajuste, porque la corrección cambia el tramo en la próxima medición. No conviene agregar `is_staff` a `_admin`: escondería una pérdida de la revisión del rol.

### C-5. Pico transitorio de memoria de 1,88 MB (FP)

**Qué pasa.** El pico y la memoria final suben unos 1 877 KB en `561bba1` o en `d7a12ff` y vuelven en `72ac1e6`, igual en tests que hacen cosas distintas.

**Tests afectados.** 23 de los 31. No aparece en AC1-008, AC3-002, AC3-003, AC4-002, AC4-004 ni AC5-003, ni en los dos sin PASSED.

**Evidencia.** M2: de +1 875 a +1 882 KB en todos. Lo describen también los informes de US-04, US-05, US-07, US-12 y US-14.

**Cómo comprobarlo.** Script 12.1 de qa-3 con `memoria_peak_mb` en AC1-001 y AC2-004.

**Destino.** B: evidencia para P-1. No baja ninguna salud, porque la mediana lo ignora.

### C-6. Tramos anteriores a la funcionalidad (FP)

**Qué pasa.** Los 19 primeros commits fallan porque faltan `oev.settings` (`e940d8f` y `f357707`), `Rol` o los modelos de `agenda` y `solicitudes`. La funcionalidad llega en `dc057b4`. Algunos tests necesitan además código posterior.

**Tests afectados.** Todos.

**Evidencia.**

| Hasta | Tests | Error |
| --- | --- | --- |
| `b7b9a84` | AC2-002, AC2-004, AC4 | `Solicitud` todavía no tiene `fecha` |
| `78208b6` | AC3-003 | `resolver_solicitud` no existe |
| `0036d3b` | AC3-003 | El aviso decía «…con ese motivo» y no «…recházala» |
| `0036d3b` | AC3-002 | «Se registró una solicitud por un bloque bloqueado», desde `78208b6`: fue un defecto real, corregido en `8d11c4c` |
| `e61af05` | Los 15 que actúan como administrador y revisan la respuesta | `302` en vez de `200`, o la preparación sin la advertencia (C-4) |

**Cómo comprobarlo.** Script 12.2 de qa-3.

**Destino.** Ninguno: los commits sin PASSED no entran en el cálculo.

### C-7. La ayuda `_en_panel` no puede dar el resultado que AC2-002 pide (documental)

**Qué pasa.** `_en_panel` da por marcado un bloque si su fecha está en `dias_bloqueados`, que guarda días completos. AC2-002 bloquea un solo bloque y exige que ese esté marcado y que otro del mismo día no. Con esa ayuda, los dos tienen siempre la misma marca. La ayuda tampoco lee los formatos anteriores a `8d11c4c`, y por eso el test falla desde `78208b6` aunque entonces el panel sí marcaba el bloque (E2).

**Tests afectados.** AC2-002.

**Evidencia.** E7: con D-1 corregido y la ayuda actual, el test falla con `dibujado=True, marcado=False`. Con la ayuda corregida, pasa.

**Cómo comprobarlo.** Leer `_en_panel` y las dos últimas aserciones de `test_ac2_002_panel_del_validador`.

**Destino.** A.2, junto con la corrección de D-1: `_en_panel` lee la marca del bloque, `str(bloque.pk) in (datos.get("bloqueados") or {}).get(iso, {})`, con el formato que propone D-1. El guion no cambia.

### C-8. Lo que los oráculos no detectan (documental)

**Qué pasa.** E6 introdujo 20 errores y la suite dejó pasar 6. El caso más claro es AC1-004: su ayuda `_cubre` repite la regla a partir de los campos del bloqueo, en vez de preguntarle al sistema.

**Tests afectados.** AC1-004, AC4-002, AC1-005, AC1-006 y AC6-003, y dos situaciones sin caso.

**Evidencia.**

| Error introducido | Suite original | Con la corrección lo detecta |
| --- | --- | --- |
| El rango deja libre su último día | Pasa | AC1-004 |
| La reserva afectada no se cancela | Pasa | AC4-002 |
| El correo no dice el motivo del bloqueo | Pasa | AC4-002 |
| Los errores del formulario no se muestran | Pasa | AC1-005, AC1-006, AC6-003 |
| La vista mensual no dibuja los bloqueos | Pasa | AC2-006, nuevo |
| Se puede bloquear un día pasado | Pasa | AC1-010, nuevo |

**Cómo comprobarlo.** En una copia, cambiar `Bloqueo.cubre` para que excluya `hasta` y correr `-m us17`.

**Destino.** A.2. En el `.py`, `_cubre` pregunta a `agenda.models.bloqueo_de(fecha, hora)` y compara el `pk`; los guiones que la usan no cambian. Los textos de AC4-002 y de C-4 están en la sección 6. Casos nuevos:

- **AC2-006, Bloqueos en la vista mensual del administrador.** Setup: un bloqueo de 08:10 a 09:40 del lunes 2027-04-05 (Mantención) y otro de todo el martes 2027-04-06 (Feriado). Ejecución: `GET` a la vista mensual de abril de 2027. Verificación: «La celda del lunes 5 muestra `"08:10 Mantención"` y no está marcada como día bloqueado.», «La celda del martes 6 está marcada como bloqueada y muestra `"Feriado"`.», «La celda del miércoles 7 no muestra ningún bloqueo.»
- **AC1-010, Bloqueo de una fecha pasada.** Ejecución: `POST` para bloquear todo el martes 2027-03-09 con el motivo Evento. Verificación: «La respuesta retorna código HTTP `200 OK` y muestra el error `"No se puede bloquear un día que ya pasó."`.», «No queda ningún bloqueo registrado.» Supuesto para su Nota: el criterio no lo dice; lo hace el sistema.
- **AC1-011** (D-7), **AC1-012** (D-5), **AC4-005** (D-3), **AC5-004** (D-6) y **AC7-004** (D-4): sus textos están en cada defecto. Van a fallar hasta que se corrija el código.

### C-9. Decisiones y documentos por poner al día (documental)

**Qué pasa.** Cuatro textos no coinciden entre sí o con el código:

1. AC2 pide distinguir los bloques bloqueados en el calendario de todos los roles, y `docs/uso.md:140` dice que al solicitante no le aparecen (D-2).
2. ADR-G-18 (aceptado el 2026-12-22) dice que las reservas afectadas se cancelan. AC4 y sus casos no lo dicen todavía, y el contexto del ADR afirma que US-17 no tiene documento de casos.
3. `docs/uso.md:373` describe un bloque «Rayado» en el panel del validador, que no existe desde `8d11c4c`. Vuelve a ser cierto si se corrige D-1.
4. La Nota de AC6-001 pide confirmar que «la fecha» de AC6 es la del registro.

**Tests afectados.** AC2-002, AC2-003, AC4-002 y AC6-001.

**Evidencia.** Lectura de los documentos citados y E2 a E4.

**Cómo comprobarlo.** `grep -n "Rayado\|bloqueados no aparecen" docs/uso.md` y la decisión de ADR-G-18.

**Destino.** A.5: ADR-17-01 (punto 1) y ADR-17-02 (punto 4) en un `docs/adr/adr-us-17-restringir-bloques.md` nuevo, y actualizar el contexto de ADR-G-18. A.2: reescribir AC4 en el `.md` con lo ya decidido: «Si el bloqueo afecta reservas ya aprobadas, el sistema debe advertirlo antes de confirmar y, al confirmar, cancelarlas y notificar a los solicitantes afectados (ADR-G-18)».

---

## 5. Defectos reales y observaciones reales menores

### D-1. El panel del validador no marca el bloque bloqueado (Media). Caso AC2-002

**Qué pasa.** Desde `8d11c4c` (#43) hasta hoy, un bloque bloqueado desaparece del panel del validador, igual que si no existiera en la jornada. Entre `9e699cd` y ese commit, el panel lo nombraba con su razón. Un día bloqueado completo sí muestra la razón en su cabecera.

**Causa.** `cargar` (`src/solicitudes/validacion.py`) arma `dias` con `disponibilidad`, que quita lo bloqueado, y `_dias_bloqueados` solo informa los bloqueos sin bloque. El commit `6531049` de esa rama reemplazó el dato anterior, `bloqueos`.

**Reproducción.** E2: con el lunes de 08:10 a 09:40 bloqueado, `dias` trae los otros cinco bloques y `dias_bloqueados` queda vacío.

**Corrección.** Armar `dias` con `jornada`, dejando fuera los días completos y lo que está «fuera de jornada», y agregar `bloqueados`, con la razón por fecha y bloque. En `_validacion.html`, una clase para el bloque, su entrada en la leyenda y la razón en `describir`. E7 validó los datos, sin cambios en las suites de US-02, US-04, US-05, US-07 y US-14.

**Impacto.** El validador no distingue un horario bloqueado de uno que no existe. No puede aprobar en él: AC3-003 lo impide.

**Destino.** A.1 en AC2-002, y A.2 de `_en_panel` en el mismo cambio (C-7).

### D-2. El solicitante no ve el bloque bloqueado entre los del día (Media). Caso AC2-003

**Qué pasa.** Desde `dc057b4` hasta hoy, los bloques del día omiten el bloqueado. AC2 pide que aparezca distinguido en el calendario de todos los roles. El motivo se lee aparte, en la lista «La sala no estará disponible» del paso 1.

**Causa.** `obtener_bloques_dia_para_usuario` (`src/solicitudes/services.py`) parte de `disponibilidad`, que excluye lo bloqueado. Es a propósito: lo dicen el comentario de `BLOQUEOS_VISIBLES` y `docs/uso.md:140`.

**Reproducción.** E3: el lunes con un bloque bloqueado ofrece 5 tarjetas, desde las 09:40, sin ninguna mención al bloqueo.

**Corrección.** Depende de ADR-17-01. Si se mantiene la letra de AC2, agregar la tarjeta deshabilitada con la razón, como la de un bloque que la persona ya pidió. Si se acepta ocultarlo, reescribir AC2 y el caso.

**Impacto.** Quien abre el día no sabe por qué falta el horario si no lee la lista lateral. Con D-4, tampoco está siempre ahí.

**Destino.** A.1 en AC2-003 y A.5 (ADR-17-01).

### D-3. Si un correo falla, los avisos siguientes no salen y bloquear responde 500 (Media). Caso AC4-003

**Qué pasa.** Al confirmar un bloqueo con reservas afectadas, si el envío de un correo falla, el administrador recibe un `500`. El bloqueo ya quedó guardado y las reservas, canceladas. Los avisos que venían después tampoco salen.

**Causa.** `liberar` (`src/solicitudes/services.py:394`) registra cada aviso con `transaction.on_commit(partial(...), robust=True)`. Al fallar, Django busca el nombre de la función para anotarlo; un `partial` no lo tiene y ese segundo error corta los avisos restantes. El comentario de esa línea promete lo contrario: «si uno falla, los demás igual salen». Es la misma causa que D-2 de US-12.

**Reproducción.** E5, en `2aa7fc9` y `de79529`: dos afectados, falla el primer correo, `500`, dos reservas canceladas y 0 correos entregados.

**Corrección.** Registrar una función con nombre o una `lambda` que fije `persona` y `solicitudes`. En E5, eso da `200` y el segundo afectado recibe su correo. Conviene corregir los cuatro avisos juntos, como propone C-9 del informe de US-12.

**Impacto.** Personas con la reserva cancelada que no se enteran, y un administrador que cree que el bloqueo no se guardó.

**Destino.** A.1 en AC4-003 y A.2: caso nuevo AC4-005, «Fallo del correo al confirmar un bloqueo». Setup: el de AC4-003 solo con Ana y Beto, con el primer envío fallando. Verificación: «La respuesta retorna código HTTP `200 OK` y confirma el bloqueo.», «El segundo afectado recibe su correo.» Necesita un commit real (`django_db(transaction=True)`), porque la captura de avisos de Django falla con el mismo error. Este caso no se validó en pytest.

### D-4. Con más de ocho bloqueos vigentes, el solicitante no lee el motivo (Media). Caso AC7-001

**Qué pasa.** Desde `dc057b4` hasta hoy, el paso 1 muestra los 8 primeros bloqueos por fecha, sin mirar el mes abierto. Del noveno en adelante el día no se puede elegir y la página no dice por qué. AC7 pide que el motivo sea visible.

**Causa.** `BLOQUEOS_VISIBLES = 8` corta la consulta del paso 1 (`src/solicitudes/views.py:474`). Los bloques sacados de una semana («fuera de jornada») también ocupan lugar en esa lista.

**Reproducción.** E3: 8 bloqueos en abril y uno el lunes 3 de mayo. En mayo, ese día no ofrece bloques, el texto dice «No hay bloques disponibles para esta fecha» y la lista muestra los 8 de abril.

**Corrección.** Filtrar por el mes que se mira con `.entre(primer día, último día)` y quitar el corte. En E7 la lista de mayo muestra solo ese bloqueo.

**Impacto.** Ocho bloqueos se alcanzan con unos feriados y una mantención semanal. El calendario sigue impidiendo pedir esos días.

**Destino.** A.1 en AC7-001 y A.2: caso nuevo AC7-004, «Motivo de un bloqueo con más de ocho vigentes». Setup: ocho bloqueos de un bloque desde el lunes 2027-04-05 y uno de todo el lunes 2027-05-03 con el detalle `"Claustro"`. Ejecución: `GET` al paso 1 en mayo de 2027. Verificación: «La página dice que la sala no está disponible el lunes 3 de mayo, con el detalle `"Claustro"`.»

### D-5. Un término muy lejano deja la petición sin respuesta y termina en 500 (Media). Caso AC1-006

**Qué pasa.** Desde `dc057b4` hasta hoy, bloquear hasta `9999-12-31`, o solo ese día, responde `500`. Con `9999-12-30` se guarda, pero la petición tarda 15 segundos.

**Causa.** `BloqueoForm.clean` (`src/agenda/forms.py:91`) calcula `disponibilidad(desde, hasta)` para todo el rango. `jornada` lo recorre día por día y, en el último día posible, la suma de un día produce `OverflowError`. Nada limita el rango: el campo «Hasta» no tiene `max`.

**Reproducción.** E4: `9999-12-31`, `500` tras 6 s; `2999-04-05`, `200` tras 1,5 s; `2037-04-05`, de inmediato.

**Corrección.** Rechazar en `BloqueoForm.clean`, antes de calcular la disponibilidad, un término a más de un año (supuesto 5), y poner `max` en el campo. Validado en E7.

**Impacto.** Un año mal escrito ocupa un proceso del servidor varios segundos. No se guarda nada cuando responde `500`.

**Destino.** A.1 en AC1-006 y A.2: caso nuevo AC1-012, «Rango con un término extremo». Ejecución: `POST` para bloquear del lunes 2027-04-05 al `9999-12-31`. Verificación: «La respuesta retorna código HTTP `200 OK` y muestra un error en el término.», «No queda ningún bloqueo registrado.»

### D-6. Levantar con un identificador que no es un número responde 500 (Media). Caso AC6-003

**Qué pasa.** Desde `dc057b4` hasta hoy, levantar con `bloqueo=abc` o vacío responde `500`. Un número que no existe responde `404`.

**Causa.** `editar_bloqueo` (`src/agenda/views.py:613`) pasa el valor sin revisar a `get_object_or_404`, que lanza `ValueError`.

**Reproducción.** E4: `abc` y vacío, `500`; `999999` y `-1`, `404`.

**Corrección.** Responder `404` si el valor no es un número, igual que cuando no existe. Validado en E7.

**Impacto.** Solo ocurre con una petición manipulada de un administrador. No cambia ningún dato. Es el mismo defecto que D-3 de US-12 y D-1 de US-05.

**Destino.** A.1 en AC6-003 y A.2: caso nuevo AC5-004, «Identificador de bloqueo manipulado». Ejecución: `POST` para levantar con `bloqueo` igual a `"abc"`, vacío y `"999999"`. Verificación: «Las tres respuestas retornan código HTTP `404 Not Found`.» A.6 (US-04): `editar_bloque` hace lo mismo al reponer un bloque de la semana (`src/agenda/views.py:458`). Se afirma por lectura.

### D-7. Se puede bloquear con un cuarto motivo, «fuera de jornada» (Media). Caso AC1-005

**Qué pasa.** Desde `8d11c4c` hasta hoy, un `POST` con el motivo `jornada` registra el bloqueo. AC1 admite tres motivos. El solicitante lee «Fuera de jornada» como razón de un día completo.

**Causa.** `8d11c4c` agregó `FUERA_DE_JORNADA` a `Motivo` para sacar un bloque de una semana. La vista lo quita de las opciones que dibuja, pero `BloqueoForm` (`src/agenda/forms.py`) valida contra la lista completa.

**Reproducción.** E4: `200`, «Bloqueaste la sala el lunes 5 de abril, todo el día (Fuera de jornada).» y un bloqueo guardado.

**Corrección.** Limitar las opciones del campo en `BloqueoForm.__init__` a los tres motivos. En el mismo cambio, darle un mensaje propio a la opción inválida: hoy sale el de Django, «Escoja una opción válida», que trata de usted. Validado en E7.

**Impacto.** Solo ocurre con una petición manipulada de un administrador. Ensucia el registro de AC6 con un motivo que no existe para el panel.

**Destino.** A.1 en AC1-005 y A.2: caso nuevo AC1-011, «Motivo interno enviado en el formulario». Ejecución: `POST` para bloquear todo el lunes 2027-04-05 con el motivo `"jornada"`. Verificación: «La respuesta retorna código HTTP `200 OK` y no confirma un bloqueo.», «No queda ningún bloqueo registrado.»

### R-1. Bloquear lee dos veces la jornada y valida dos veces el bloqueo (Baja). Caso AC1-001

**Qué pasa.** De las 19 consultas de AC1-001, 4 repiten otra: la jornada, sus áreas y las dos restricciones de la tabla. Existe desde `dc057b4`, y desde `7770bef` cuesta el doble, porque cada lectura de la jornada trae también las áreas.

**Causa.** `BloqueoForm.clean` lee la jornada para saber si queda algo que bloquear, y `_contexto` la vuelve a leer para dibujar la respuesta. `full_clean` corre en el formulario y otra vez en `services.bloquear`.

**Reproducción.** E1 (sentencias repetidas) y E8: la lectura repetida suma 1 consulta y entre 62 y 74 KB de pico por `POST` desde `7770bef`.

**Corrección.** Que `BloqueoForm.clean` consulte solo si existe un bloque libre en el rango, sin traer las áreas. La segunda validación protege a los otros llamadores de `bloquear` y puede quedarse. Se esperan 1 o 2 consultas menos por bloqueo.

**Impacto.** Solo lo nota el administrador al bloquear. Afecta también a AC1-003, AC1-004, AC1-007, AC4-001 a AC4-004, AC6-001 y AC6-004.

**Destino.** A.1 en AC1-001.

### R-2. La vista mensual consulta al administrador una vez por bloqueo (Baja). Caso AC6-001

**Qué pasa.** Desde `dc057b4`, la vista mensual hace una consulta más por cada bloqueo del mes: 7, 8, 10 y 12 con 0, 1, 3 y 5 bloqueos. La respuesta de cada `POST` de bloqueo dibuja la misma vista.

**Causa.** `_calendario.html` escribe «Lo bloqueó …» con `b.bloqueado_por.email`, y `bloqueos_por_fecha` (`src/agenda/models.py`) solo trae el bloque.

**Reproducción.** E10.

**Corrección.** `select_related("bloque", "bloqueado_por")` en `bloqueos_por_fecha`. En E7 la vista queda en 7 consultas con cualquier cantidad, y AC6-001 baja de 27 a 25.

**Impacto.** Crece con los bloqueos del mes. Es la vista por defecto del administrador.

**Destino.** A.1 en AC6-001.

### R-3. Un rango de más de un año se describe sin el año (Baja). Caso AC1-004

**Qué pasa.** Desde `dc057b4`, un bloqueo del 5 de abril de 2027 al 5 de abril de 2037 se anuncia como «del 5 al 5 de abril». Lo leen así el administrador, el registro y el solicitante.

**Causa.** `Bloqueo.periodo` (`src/agenda/models.py`) compara el mes de los extremos y no el año.

**Reproducción.** E4: el aviso, el registro y el paso 1 dicen «Del 5 al 5 de abril, todo el día».

**Corrección.** Escribir el año cuando los extremos son de años distintos. Con el límite de D-5, el caso queda casi eliminado.

**Impacto.** Confunde, pero no cambia qué fechas se bloquean.

**Destino.** A.1 en AC1-004.

### R-4. El aviso de levantar no dice que otro bloqueo sigue vigente (Baja). Caso AC5-001

**Qué pasa.** Con un bloqueo de 08:10 a 09:40 y otro de todo el mismo día, al levantar el del día el aviso dice «La sala vuelve a estar disponible el lunes 5 de abril, todo el día». El bloque de las 08:10 sigue bloqueado, como corresponde.

**Causa.** `editar_bloqueo` (`src/agenda/views.py:622`) arma el aviso solo con el bloqueo levantado.

**Reproducción.** E4: después de levantar, el solicitante recibe las tarjetas desde las 09:40.

**Corrección.** Si otro bloqueo vigente alcanza las mismas fechas, agregarlo al aviso.

**Impacto.** El administrador puede creer que liberó un horario que sigue bloqueado. El solicitante ve los horarios correctos.

**Destino.** A.1 en AC5-001.

---

## 6. Análisis test por test

Cada ajuste (A.4) va con una Nota `Ajuste de salud:` que nombra los commits ajenos y la parte que se descuenta. La etiqueta se quita cuando la métrica dé 100 sin ella.

### AC1: Bloqueo de un bloque, un día o un rango con su motivo

#### Caso AC1-001 · Bloqueo de un día completo con el motivo Evento

- **Salud:** 76/100 (`consultas_db` 76, `consultas_lectura` 75, `memoria_peak_mb` 0, `memoria_final_mb` 8). Con ajuste: 93/100.
- **Resultado:** PASSED en 21 commits, desde `2aa7fc9`.
- **Veredicto:** Defecto real.
- **Por qué:** el bloqueo del día se registra y se confirma con su motivo. De las 19 consultas, 4 repiten una lectura o una validación (R-1). En `7770bef` pasa de 17 a 19 y el pico sube 171,2 KB: una consulta y unos 62 KB son de esa repetición, y el resto, de las áreas de US-05 (C-1).
- **Observaciones de la prueba:** `_cubre` lee los campos del bloqueo y no le pregunta al sistema (C-8).
- **Qué hacer:**
  - A.1 (R-1): Etiqueta y Observación QA, prioridad Baja.
  - A.2: `_cubre` con `bloqueo_de` (C-8). El guion no cambia.
  - A.4: `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_60` y `memoria_final_mb:sum_90`, por la parte de US-05 en `7770bef`. La Nota dice que la parte de R-1 no se descuenta.
- **¿Se descarta con certeza?:** Sí el origen del salto. El reparto del pico se apoya en AC1-004, que hace la misma petición (sección 3, límites).

#### Caso AC1-002 · Recuadro para bloquear un día con sus opciones y sus motivos

- **Salud:** 80/100 (`consultas_db` 67, `consultas_lectura` 67, `memoria_peak_mb` 36, `memoria_final_mb` 25). Con ajuste: 98/100.
- **Resultado:** PASSED en 21 commits, desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** solo abre la vista mensual, sin bloqueos. La única consulta nueva (de 6 a 7) y los 97,3 KB del pico son las áreas que `7770bef` lee con la jornada (C-1).
- **Observaciones de la prueba:** Ninguna. Exige los tres motivos exactos en el formulario; que el servidor acepte un cuarto es D-7.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90`, porque toda la subida llega con `7770bef`.
- **¿Se descarta con certeza?:** Sí. E1 muestra una sola sentencia nueva, la de `agenda_bloque_areas`.

#### Caso AC1-003 · Bloqueo de un solo bloque con el motivo Mantención

- **Salud:** 77/100 (`consultas_db` 80, `consultas_lectura` 79, `memoria_peak_mb` 0, `memoria_final_mb` 11). Con ajuste: 93/100.
- **Resultado:** PASSED en 21 commits, desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** registra el bloqueo solo del bloque pedido. Sube de 20 a 22 consultas en `7770bef`; una es de US-05 y la otra, de la lectura repetida de la jornada (R-1). Del pico, 71 de 170 KB son de esa repetición (E8).
- **Observaciones de la prueba:** con `_cubre` original, un bloqueo de un bloque que cubriera todo el día solo lo detecta AC2-001. Con la corrección lo detecta también este caso (E6).
- **Qué hacer:**
  - A.2: `_cubre` con `bloqueo_de` (C-8).
  - A.4: `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_60` y `memoria_final_mb:sum_90`, solo por la parte de US-05.
- **¿Se descarta con certeza?:** Sí para la parte ajena. La propia es R-1, que lleva AC1-001.

#### Caso AC1-004 · Bloqueo de un rango de fechas con el motivo Feriado

- **Salud:** 76/100 (`consultas_db` 76, `consultas_lectura` 75, `memoria_peak_mb` 0, `memoria_final_mb` 10). Con ajuste: 93/100.
- **Resultado:** PASSED en 21 commits, desde `2aa7fc9`.
- **Veredicto:** Defecto real.
- **Por qué:** el rango del 6 al 8 de abril cubre sus tres días. El mismo aviso pierde el año si el rango dura más de uno (R-3). La salud baja por `7770bef`: de 17 a 19 consultas y 171,4 KB de pico, 74 de ellos por la lectura repetida (C-1, R-1).
- **Observaciones de la prueba:** es el oráculo más débil de la historia. Si el sistema dejara libre el último día del rango, el test pasaría igual, porque `_cubre` repite la regla (C-8).
- **Qué hacer:**
  - A.1 (R-3): Etiqueta y Observación QA, prioridad Baja.
  - A.2: `_cubre` con `bloqueo_de` (C-8). El guion no cambia.
  - A.4: `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_60` y `memoria_final_mb:sum_90`, solo por la parte de US-05.
- **¿Se descarta con certeza?:** Sí. Con la ayuda corregida el test pasa en `de79529`, así que el último día sí queda bloqueado.

#### Caso AC1-005 · Motivo vacío o distinto de mantención, feriado o evento

- **Salud:** 50/100 (`duracion_ejecucion` 0, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0).
- **Resultado:** PASSED en 47 commits, desde `dc057b4`. En los 26 primeros la petición no llegaba a la vista (C-4).
- **Veredicto:** Defecto real.
- **Por qué:**
  - Sin motivo y con «vacaciones» no se registra nada. Con el motivo interno `jornada`, sí (D-7).
  - El objetivo de 4 consultas es el de dos redirecciones. Las dos peticiones reales hacen 18: 16 desde `2aa7fc9` y 2 más desde `7770bef`.
- **Observaciones de la prueba:** no revisa el código HTTP ni el mensaje de error.
- **Qué hacer:**
  - A.1 (D-7): Etiqueta y Observación QA, prioridad Media.
  - A.2: agregar al inicio de la Verificación «Las dos respuestas retornan código HTTP `200 OK`.», «La primera muestra el error `"Elige el motivo: mantención, feriado o evento."`» y «y la segunda muestra un error del formulario.», en el `.md` y en el `.py`.
  - A.2: agregar el caso AC1-011 (D-7).
- **¿Se descarta con certeza?:** Sí la salud: contada desde `2aa7fc9` es 76. No lleva ajuste, porque lo corrige la A.2.

#### Caso AC1-006 · Rango con el término anterior al inicio

- **Salud:** 50/100 (`duracion_ejecucion` 0, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0).
- **Resultado:** PASSED en 47 commits, desde `dc057b4`. Los 26 primeros, con una redirección (C-4).
- **Veredicto:** Defecto real.
- **Por qué:**
  - El rango invertido se rechaza con «El bloqueo tiene que terminar el mismo día o después.». El otro borde del rango, un término extremo, responde `500` (D-5).
  - La salud compara las 7 consultas de hoy con las 2 de una redirección. De las 5 de diferencia, 4 aparecen cuando la petición llega a la vista y 1 es de `7770bef`.
- **Observaciones de la prueba:** pasaría con cualquier respuesta que no confirme, incluido un error del servidor.
- **Qué hacer:**
  - A.1 (D-5): Etiqueta y Observación QA, prioridad Media.
  - A.2: agregar al inicio de la Verificación «La respuesta retorna código HTTP `200 OK`» y «y muestra el error `"El bloqueo tiene que terminar el mismo día o después."`.», en el `.md` y en el `.py`.
  - A.2: agregar los casos AC1-010 (C-8) y AC1-012 (D-5).
- **¿Se descarta con certeza?:** Sí. E9 muestra que el test corregido falla en todo el tramo de redirecciones.

#### Caso AC1-007 · Doble envío del mismo bloqueo

- **Salud:** 75/100 (`consultas_db` 73, `consultas_lectura` 72, `memoria_peak_mb` 0, `memoria_final_mb` 0). Con ajuste: 91/100.
- **Resultado:** PASSED en 21 commits, desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** el segundo envío se rechaza con «Eso ya está bloqueado». Son dos `POST`, y por eso el salto de `7770bef` es doble: de 30 a 34 consultas y 312,2 KB de pico, con 2 consultas y 141 KB de la lectura repetida (R-1). Tiene 9 consultas duplicadas, el segundo mayor número de la historia.
- **Observaciones de la prueba:** los envíos son seguidos, no simultáneos. Dos a la vez no se probaron (sección 3, límites).
- **Qué hacer:**
  - A.4: `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_50` y `memoria_final_mb:sum_90`, solo por la parte de US-05.
- **¿Se descarta con certeza?:** Sí para la parte ajena. Queda en 91 por R-1.

#### Caso AC1-008 · Bloqueo sin sesión o con una cuenta que no es administradora

- **Salud:** 80/100 (`consultas_db` 0, `consultas_lectura` 0). Con ajuste: 98/100.
- **Resultado:** PASSED en 47 commits, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** las tres peticiones se rechazan antes de la vista. Las 2 consultas nuevas (de 4 a 6) son la lectura del rol del solicitante y la del validador, desde `2aa7fc9` (C-2).
- **Observaciones de la prueba:** Ninguna. Detecta que se quite la revisión del rol (E6).
- **Qué hacer:**
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90`, porque las dos consultas son de `auth_group`.
- **¿Se descarta con certeza?:** Sí. No se ejecuta código de US-17.

#### Caso AC1-009 · Bloqueo sin token CSRF

- **Salud:** 100/100.
- **Resultado:** PASSED en 47 commits, desde `dc057b4`.
- **Veredicto:** Sano.
- **Por qué:** Django rechaza el `POST` sin token con `403` y sin tocar la base. La etiqueta `sin_db` es correcta.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

### AC2: Bloques bloqueados distinguidos en el calendario de cada rol

#### Caso AC2-001 · Bloque bloqueado en la vista semanal del administrador

- **Salud:** 73/100 (`consultas_db` 25, `consultas_lectura` 25, `memoria_peak_mb` 42, `memoria_final_mb` 36). Con ajuste: 97/100.
- **Resultado:** PASSED en 21 commits, desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** el bloque bloqueado sale marcado y el otro no. La vista semanal pasa de 8 a 11 consultas en `7770bef`: las áreas de dos lecturas de la jornada y la lista de áreas activas (C-1). Con un objetivo de 8, esas 3 bastan para dejar la métrica en 25.
- **Observaciones de la prueba:** solo cubre la vista semanal. La mensual, que es la vista por defecto, no tiene caso (C-8).
- **Qué hacer:**
  - A.2: agregar el caso AC2-006, vista mensual (C-8).
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90`, porque toda la subida es de `7770bef`.
- **¿Se descarta con certeza?:** Sí. La lectura repetida de esta vista es de US-04 (su R-1).

#### Caso AC2-002 · Bloque bloqueado en el panel del validador

- **Salud:** 0/100 (sin ningún PASSED).
- **Resultado:** ERROR en los 2 primeros commits y FAILED en los otros 64. Desde `78208b6` falla con «El panel no distingue el bloque bloqueado (dibujado=False, marcado=False)».
- **Veredicto:** Defecto real.
- **Por qué:**
  - Hoy falla por la razón que dice: el bloque de 08:10 no está en los datos del panel (D-1, E2).
  - Entre `9e699cd` y `8d11c4c` falla por otra: el panel sí lo marcaba, con un formato que la ayuda no lee (C-7).
- **Observaciones de la prueba:** no puede pasar ni con el defecto corregido, porque `_en_panel` marca la fecha completa (C-7).
- **Qué hacer:**
  - A.1 (D-1): Etiqueta y Observación QA, prioridad Media. Debe decir que `_en_panel` se corrige en el mismo cambio.
  - A.2: `_en_panel` con la marca por bloque (C-7). El guion no cambia.
- **¿Se descarta con certeza?:** Sí. Con el código y la ayuda corregidos, pasa (E7).

#### Caso AC2-003 · Bloque bloqueado en los bloques del día del solicitante

- **Salud:** 0/100 (sin ningún PASSED).
- **Resultado:** FAILED siempre. Desde `dc057b4`, 47 commits con «Los bloques del día omiten el bloque bloqueado en vez de distinguirlo».
- **Veredicto:** Defecto real.
- **Por qué:** el solicitante recibe las tarjetas desde las 09:40 y ninguna de las 08:10 (D-2, E3). El sistema lo hace a propósito, contra la letra de AC2.
- **Observaciones de la prueba:** su Nota ya advierte que el caso cambia si el equipo acepta ocultar el bloque, y pide un ADR.
- **Qué hacer:**
  - A.1 (D-2): Etiqueta y Observación QA, prioridad Media.
  - A.5 (ADR-17-01): decidir si ocultar el bloque y listar el motivo aparte cumple AC2. Agregar a la Nota `Depende de ADR-17-01`.
- **¿Se descarta con certeza?:** Sí que el bloque no aparece. Si eso es un defecto depende de ADR-17-01.

#### Caso AC2-004 · Bloque bloqueado en los bloques del día del personal de apoyo

- **Salud:** 98/100 (`memoria_peak_mb` 92, `memoria_final_mb` 85). Con ajuste: 99/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** solo baja la memoria. `8d11c4c` la redujo (−109,7 KB de pico) y fijó un mínimo especial; `e61af05` sumó 10,5 KB de pico y 11,4 finales con la página base (C-3). Las 7 consultas no cambian.
- **Observaciones de la prueba:** Ninguna. La vista es de US-14.
- **Qué hacer:**
  - A.4: `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_70`, por `e61af05` (10,5 de 12,6 KB y 11,1 de 15,9 KB sobre el objetivo).
- **¿Se descarta con certeza?:** Sí para `e61af05`. El resto son pasos menores que la tolerancia.

#### Caso AC2-005 · Mismo bloque de la jornada en la semana siguiente

- **Salud:** 67/100 (`consultas_db` 25, `consultas_lectura` 25, `memoria_peak_mb` 19, `memoria_final_mb` 5). Con ajuste: 97/100.
- **Resultado:** PASSED en 21 commits, desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** abre la misma vista que AC2-001 en la semana siguiente y tiene el mismo salto de 8 a 11 consultas. Su memoria baja más (19 y 5) porque su objetivo es menor: 789 KB de pico frente a 1 119.
- **Observaciones de la prueba:** Ninguna. Es el único que detecta una marca repetida todas las semanas (E6).
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90`, porque toda la subida es de `7770bef` (C-1).
- **¿Se descarta con certeza?:** Sí.

### AC3: Bloque bloqueado sin solicitud ni aprobación

#### Caso AC3-001 · Bloque bloqueado enviado en el paso 1 de la solicitud

- **Salud:** 73/100 (`duracion_ejecucion` 98, `consultas_db` 41, `consultas_lectura` 36, `memoria_peak_mb` 0, `memoria_final_mb` 59). Con ajuste: 96/100.
- **Resultado:** PASSED en 47 commits, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** el envío se rechaza con el aviso de bloques no disponibles. Mide el paso 1 de US-02, que va de un objetivo de 27 consultas a 35: +1 en `d7a12ff`, +3 en `7770bef`, +1 en `5f55e1f` y +3 en `758fc2d` (C-1, C-3). Sus 14 duplicadas son del asistente.
- **Observaciones de la prueba:** el rechazo lo decide `disponibilidad`. Quitar el bloqueo de `impedimento` no lo hace fallar, pero sí a AC3-002 y AC3-003 (E6).
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_60`, por los cuatro commits citados.
- **¿Se descarta con certeza?:** Sí en consultas y pico. En la memoria final, 27,2 de 46,4 KB; el resto son pasos pequeños. `duracion_ejecucion` (98) no se ajusta.

#### Caso AC3-002 · Bloqueo creado entre el paso 1 y el envío de la solicitud

- **Salud:** 84/100 (`consultas_db` 25, `consultas_lectura` 14, `memoria_peak_mb` 99). Con ajuste: 98/100.
- **Resultado:** PASSED en 28 commits, desde `8d11c4c`. De `78208b6` a `0036d3b` detectó un defecto real, ya corregido: se registraba una solicitud por un bloque bloqueado.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** el envío final no registra la solicitud. `d7a12ff` bajó la petición de 18 a 8 consultas y fijó ese mínimo. Después suben 3, ninguna de US-17: 1 en `7770bef` y 2 lecturas de `Parametros` en `758fc2d` (C-3).
- **Observaciones de la prueba:** no revisa qué ve la persona, solo que no diga «Solicitud completa». El criterio no pide un mensaje.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90`, por `7770bef` y `758fc2d`.
- **¿Se descarta con certeza?:** Sí. El pico (99) queda a 0,6 KB de la tolerancia y no se ajusta.

#### Caso AC3-003 · Aprobación de una solicitud pendiente cuyo bloque se bloqueó

- **Salud:** 95/100 (`consultas_db` 75, `consultas_lectura` 75). Con ajuste: 100/100.
- **Resultado:** PASSED en 28 commits, desde `8d11c4c`. Antes, de `124ae67` a `0036d3b`, fallaba solo por el texto del aviso (C-6).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** la aprobación se rechaza con `400` y la solicitud sigue pendiente. La consulta nueva (de 8 a 9) es la del rol, en `fe9d8f1` (C-2).
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90`, porque la consulta es de US-08.
- **¿Se descarta con certeza?:** Sí.

### AC4: Advertencia y aviso a las reservas aprobadas afectadas

#### Caso AC4-001 · Bloqueo sobre una reserva aprobada

- **Salud:** 75/100 (`consultas_db` 67, `consultas_lectura` 67, `memoria_peak_mb` 2, `memoria_final_mb` 18). Con ajuste: 91/100.
- **Resultado:** PASSED en 21 commits, desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** la primera petición no guarda nada y lista la reserva de Ana. Pasa de 12 a 14 consultas en `7770bef`, una por US-05 y otra por la lectura repetida. Del pico, 70 de 155,8 KB son de R-1 (E8).
- **Observaciones de la prueba:** solo tiene reservas aprobadas, como AC4. El sistema advierte también las pendientes (E4).
- **Qué hacer:**
  - A.4: `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_50` y `memoria_final_mb:sum_90`, solo por la parte de US-05.
- **¿Se descarta con certeza?:** Sí para la parte ajena.

#### Caso AC4-002 · Confirmación del bloqueo con una reserva afectada

- **Salud:** 80/100 (`consultas_db` 80, `consultas_lectura` 78, `memoria_peak_mb` 6, `memoria_final_mb` 40). Con ajuste: 93/100.
- **Resultado:** PASSED en 21 commits, desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** guarda el bloqueo y envía un correo a Ana con la fecha y la hora. Sube de 20 a 22 consultas y 139,4 KB de pico en `7770bef`, la mitad por R-1.
- **Observaciones de la prueba:** no revisa que la reserva quede cancelada, que es lo que decidió ADR-G-18, ni que el correo diga el motivo. Las dos cosas ocurren hoy (E4), pero si se rompen el test no lo nota (E6).
- **Qué hacer:**
  - A.2: agregar a la Verificación, después del horario, «y el motivo del bloqueo, `"Evento"`.» y «La reserva de Ana queda cancelada.», en el `.md` y en el `.py` (con `reserva.refresh_from_db()`).
  - A.2: reescribir AC4 según ADR-G-18 (C-9).
  - A.4: `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_50` y `memoria_final_mb:sum_90`, solo por la parte de US-05.
- **¿Se descarta con certeza?:** Sí. Con las aserciones nuevas sigue pasando en `de79529`.

#### Caso AC4-003 · Reservas aprobadas de varios solicitantes junto a solicitudes no afectadas

- **Salud:** 78/100 (`consultas_db` 78, `consultas_lectura` 75, `memoria_peak_mb` 0, `memoria_final_mb` 27). Con ajuste: 92/100.
- **Resultado:** PASSED en 21 commits, desde `2aa7fc9`.
- **Veredicto:** Defecto real.
- **Por qué:**
  - Advierte tres reservas y envía un correo a Ana y otro a Beto. Si el primer correo falla, no llega ninguno y la respuesta es `500` (D-3, E5).
  - Son dos peticiones: de 36 a 40 consultas y 292,5 KB de pico en `7770bef`, con 2 consultas y 140 KB de R-1.
- **Observaciones de la prueba:** no revisa el código HTTP, pero sí el bloqueo y los correos. Es el único que detecta un aviso a quien no corresponde (E6).
- **Qué hacer:**
  - A.1 (D-3): Etiqueta y Observación QA, prioridad Media.
  - A.2: agregar el caso AC4-005, fallo del correo (D-3).
  - A.4: `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_50` y `memoria_final_mb:sum_90`, solo por la parte de US-05.
- **¿Se descarta con certeza?:** Sí. D-3 se reprodujo con un commit real, en dos commits de `main`.

#### Caso AC4-004 · Reserva aprobada nueva entre la advertencia y la confirmación

- **Salud:** 73/100 (`consultas_db` 67, `consultas_lectura` 67, `memoria_peak_mb` 0, `memoria_final_mb` 0). Con ajuste: 91/100.
- **Resultado:** PASSED en 21 commits, desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** al aparecer la reserva de Beto, el sistema vuelve a advertir y no guarda. Son 14 consultas, 2 más que en `eed76db`. Su memoria final parte de solo 142,8 KB, y por eso 69,9 KB más la dejan en 0.
- **Observaciones de la prueba:** Ninguna. Detecta que se acepte cualquier confirmación (E6).
- **Qué hacer:**
  - A.4: `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_50` y `memoria_final_mb:sum_90`, sin la parte de R-1 (1 consulta y 73 KB de pico).
- **¿Se descarta con certeza?:** Sí para la parte ajena.

### AC5: Levantamiento de un bloqueo

#### Caso AC5-001 · Levantamiento de un bloqueo vigente

- **Salud:** 76/100 (`consultas_db` 67, `consultas_lectura` 63, `memoria_peak_mb` 0, `memoria_final_mb` 30). Con ajuste: 98/100.
- **Resultado:** PASSED en 21 commits, desde `2aa7fc9`.
- **Veredicto:** Defecto real.
- **Por qué:** levanta el bloqueo y el bloque vuelve a ofrecerse. Si otro bloqueo cubre el mismo horario, el aviso no lo dice (R-4). Levantar no usa `BloqueoForm`, así que aquí nada es de R-1. De 18 a 21 consultas: 2 de las áreas (`7770bef`, una por petición) y 1 de `Parametros` (`758fc2d`).
- **Observaciones de la prueba:** no cubre dos bloqueos superpuestos.
- **Qué hacer:**
  - A.1 (R-4): Etiqueta y Observación QA, prioridad Baja.
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90`, por `7770bef` y `758fc2d`.
- **¿Se descarta con certeza?:** Sí. E8 da el mismo salto con y sin la lectura repetida.

#### Caso AC5-002 · Levantamiento de un bloqueo ya levantado

- **Salud:** 40/100 (`duracion_ejecucion` 0, `consultas_db` 0, `consultas_lectura` 0, `consultas_escritura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0).
- **Resultado:** PASSED en 47 commits, desde `dc057b4`. En los 26 primeros no llegaba a la vista (C-4).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** es la salud más baja entre los que pasan. El objetivo de 2 consultas y 0 escrituras es el de una redirección; el levantamiento real hace 8 lecturas y 1 escritura, que es el `UPDATE` condicionado.
- **Observaciones de la prueba:** revisa bien que no cambien el autor, el motivo ni la hora. No revisa la respuesta.
- **Qué hacer:**
  - A.2: agregar al inicio de la Verificación «La respuesta retorna código HTTP `200 OK`» y «y muestra el aviso `"Ese bloqueo ya estaba levantado."`.», en el `.md` y en el `.py`.
- **¿Se descarta con certeza?:** Sí. Contada desde `2aa7fc9`, la salud es 77, y lo que falta es de C-1.

#### Caso AC5-003 · Levantamiento sin sesión o con una cuenta que no es administradora

- **Salud:** 80/100 (`consultas_db` 0, `consultas_lectura` 0). Con ajuste: 98/100.
- **Resultado:** PASSED en 47 commits, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** el bloqueo sigue vigente tras las tres peticiones rechazadas. Como en AC1-008, las consultas van de 4 a 6 por el rol en `2aa7fc9`, y ninguna otra métrica baja.
- **Observaciones de la prueba:** Ninguna. Falla si se quita la revisión del rol (E6).
- **Qué hacer:**
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90` (C-2).
- **¿Se descarta con certeza?:** Sí.

### AC6: Registro de bloqueos y levantamientos

#### Caso AC6-001 · Registro de un bloqueo con su administrador, su fecha y su motivo

- **Salud:** 76/100 (`consultas_db` 75, `consultas_lectura` 74, `memoria_peak_mb` 0, `memoria_final_mb` 13). Con ajuste: 95/100.
- **Resultado:** PASSED en 21 commits, desde `2aa7fc9`.
- **Veredicto:** Defecto real.
- **Por qué:**
  - El registro muestra el bloqueo con el correo de Ana, la fecha y el motivo.
  - La vista mensual, que aquí se dibuja dos veces, lee al administrador una vez por bloqueo (R-2). Son 2 de sus 27 consultas.
  - En `7770bef` sube de 24 a 27: 2 de US-05 y 1 de R-1.
- **Observaciones de la prueba:** su Nota pide confirmar qué es «la fecha» de AC6.
- **Qué hacer:**
  - A.1 (R-2): Etiqueta y Observación QA, prioridad Baja.
  - A.4: `consultas_db:sum_70`, `consultas_lectura:sum_70`, `memoria_peak_mb:sum_70` y `memoria_final_mb:sum_90`, solo por la parte de US-05.
  - A.5 (ADR-17-02): confirmar que «la fecha» es la del registro, como está implementado.
- **¿Se descarta con certeza?:** Sí. Con R-2 corregido hace 25 consultas (E7).

#### Caso AC6-002 · Registro de un levantamiento hecho por otro administrador

- **Salud:** 76/100 (`consultas_db` 75, `consultas_lectura` 73, `memoria_peak_mb` 11, `memoria_final_mb` 0). Con ajuste: 98/100.
- **Resultado:** PASSED en 21 commits, desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** el registro conserva el bloqueo de Ana y agrega el levantamiento de Beto. De 16 a 18 consultas, una por cada vista dibujada (`7770bef`). Levantar no repite la lectura de la jornada, y por eso el ajuste es mayor que en AC6-001.
- **Observaciones de la prueba:** Ninguna. Es el único que detecta un registro sin levantamientos (E6).
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90`, porque la subida es de `7770bef` (163,7 de 165,2 KB de pico).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC6-003 · Levantamiento sin motivo

- **Salud:** 50/100 (`duracion_ejecucion` 0, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0).
- **Resultado:** PASSED en 47 commits, desde `dc057b4`. Los 26 primeros, con dos redirecciones (C-4).
- **Veredicto:** Defecto real.
- **Por qué:**
  - Sin motivo o con espacios, el bloqueo sigue vigente. El otro campo del mismo formulario no se valida: un identificador que no es un número responde `500` (D-6).
  - Las consultas pasan de 4 a 14 al llegar a la vista, y a 16 con `7770bef`.
- **Observaciones de la prueba:** no revisa el código HTTP ni el mensaje.
- **Qué hacer:**
  - A.1 (D-6): Etiqueta y Observación QA, prioridad Media.
  - A.2: agregar al inicio de la Verificación «Las dos respuestas retornan código HTTP `200 OK`» y «y muestran el error `"Escribe por qué se levanta el bloqueo."`.», en el `.md` y en el `.py`.
  - A.2: agregar el caso AC5-004 (D-6).
  - A.6 (US-04): el mismo `500` al reponer un bloque de la semana (D-6).
- **¿Se descarta con certeza?:** Sí. La salud contada desde `2aa7fc9` es 74.

#### Caso AC6-004 · Responsable enviado en el formulario del bloqueo

- **Salud:** 82/100 (`consultas_db` 76, `consultas_lectura` 75, `memoria_peak_mb` 0, `memoria_final_mb` 68). Con ajuste: 93/100.
- **Resultado:** PASSED en 21 commits, desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** el bloqueo queda a nombre de Ana aunque el formulario mande a Beto. Mismo `POST` que AC1-001 y mismo salto (de 17 a 19 consultas). Su memoria final sube solo 31,3 KB en `7770bef` y queda en 68.
- **Observaciones de la prueba:** Ninguna. Falla si el responsable se toma del formulario (E6).
- **Qué hacer:**
  - A.4: `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_60` y `memoria_final_mb:sum_90`, sin la parte de R-1 (1 consulta y 71 KB de pico).
- **¿Se descarta con certeza?:** Sí para la parte ajena.

### AC7: Motivo visible para el solicitante

#### Caso AC7-001 · Motivo y detalle del bloqueo de un bloque en el paso 1 de la solicitud

- **Salud:** 79/100 (`consultas_db` 53, `consultas_lectura` 47, `memoria_peak_mb` 28, `memoria_final_mb` 61). Con ajuste: 98/100.
- **Resultado:** PASSED en 47 commits, desde `dc057b4`.
- **Veredicto:** Defecto real.
- **Por qué:**
  - Con un solo bloqueo, el paso 1 dice la fecha, la hora, el motivo y el detalle. Con más de ocho vigentes, deja de decir los siguientes (D-4).
  - Mide la página de US-02: de 17 a 21 consultas, una en cada uno de `d7a12ff`, `7770bef`, `5f55e1f` y `758fc2d`.
- **Observaciones de la prueba:** el escenario tiene un solo bloqueo y no puede ver el corte.
- **Qué hacer:**
  - A.1 (D-4): Etiqueta y Observación QA, prioridad Media.
  - A.2: agregar el caso AC7-004 (D-4).
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_80`, por los cuatro commits citados y `e61af05` (C-1, C-3).
- **¿Se descarta con certeza?:** Sí. E3 y E7 reproducen el corte y su corrección.

#### Caso AC7-002 · Motivo de un día completo bloqueado en el paso 1 de la solicitud

- **Salud:** 79/100 (`consultas_db` 53, `consultas_lectura` 47, `memoria_peak_mb` 27, `memoria_final_mb` 59). Con ajuste: 98/100.
- **Resultado:** PASSED en 47 commits, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** el día completo aparece en la lista con «Feriado» y su detalle. La página es la de AC7-001, con las mismas 4 consultas ajenas. En memoria, `7770bef` agrega 100,8 KB de pico.
- **Observaciones de la prueba:** Ninguna. En el calendario, el día bloqueado se ve igual que uno sin cupos; que se distinga es AC2 (D-2).
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_80` (C-1, C-3).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC7-003 · Detalle del bloqueo con código HTML o JavaScript

- **Salud:** 78/100 (`consultas_db` 53, `consultas_lectura` 47, `memoria_peak_mb` 27, `memoria_final_mb` 52). Con ajuste: 96/100.
- **Resultado:** PASSED en 47 commits, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** el detalle sale escapado. No analiza el HTML en la Ejecución, y por eso su memoria final parte de 309,2 KB, más baja que las de AC7-001 y AC7-002. Las consultas son las mismas (de 17 a 21, todas ajenas).
- **Observaciones de la prueba:** Ninguna. Falla si se quita el escape (E6).
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_60`, por `d7a12ff`, `7770bef`, `5f55e1f` y `758fc2d`.
- **¿Se descarta con certeza?:** Sí. En la memoria final solo 28,3 de 45,1 KB vienen de saltos mayores que la tolerancia, y el N lo refleja.

---

## 7. Salud global recalculada

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta | 31 | 70 |
| Reproducción M1 | 31 | 70,19 |
| Prevista tras el consumo, con las etiquetas propuestas | 31 | 83,35 |
| Además, con las A.2 de C-4 medidas (los cuatro tests contados desde `2aa7fc9`) | 31 | 87,00 |
| M1 sin la parte ajena de C-1 | 31 | 81,16 |
| Además, sin C-2 | 31 | 82,61 |
| Además, sin C-3 | 31 | 84,19 |
| Además, sin C-4 | 31 | 90,97 |

Las dos primeras previsiones usan etiquetas, que descuentan 90 % como máximo. Las cuatro últimas filas quitan toda la parte ajena. Ninguna cuenta los casos nuevos: AC1-011, AC1-012, AC4-005, AC5-004 y AC7-004 entrarán con 0 hasta que se corrijan sus defectos, y la salud bajará por una razón real.

Tests bajo 100 en el último escenario:

| Test | Salud | Causa restante |
| --- | --- | --- |
| AC2-002 | 0 | D-1 y C-7 |
| AC2-003 | 0 | D-2, a la espera de ADR-17-01 |
| AC1-007, AC4-004 | 90 | R-1 |
| AC4-001 | 92 | R-1 |
| AC1-003, AC1-004, AC4-002, AC4-003, AC6-004 | 93 | R-1 |
| AC1-001 | 94 | R-1 |
| AC6-001 | 95 | R-1 |
| AC3-001, AC7-003 | 98 | Pasos de memoria menores que la tolerancia |
| AC7-001, AC7-002 | 99 | Pasos de memoria menores que la tolerancia |

**Lo que esto dice de la herramienta.**

- B: evidencia para P-1 (un test de control vacío por commit). El pico de C-5 mide lo mismo en 23 tests que hacen cosas distintas, incluido AC1-009, que no toca la base.
- B: un PASSED que no ejecutó la vista fija un objetivo imposible de cumplir después (C-4). Propuesta: avisar cuando, sin cambiar el resultado, las consultas de un test se multiplican por 3 o más entre dos commits. En los cuatro casos pasan de 2 o 4 a entre 6 y 16. Pendiente nuevo.
- B: un escalón reciente y permanente resta puntos hasta que la mediana lo absorbe (C-1, 10 commits más). Las etiquetas de esos tests habrá que quitarlas entonces.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Destino | Prioridad |
| --- | --- | --- | --- | --- | --- |
| 1 | Que un correo fallido no corte los demás avisos ni responda `500` | Observación QA en AC4-003; `src/solicitudes/services.py`, `liberar` | D-3 | A.1 | Media |
| 2 | Marcar el bloque bloqueado en el panel del validador | Observación QA en AC2-002; `src/solicitudes/validacion.py` y `_validacion.html` | D-1 | A.1 | Media |
| 3 | Leer la marca por bloque en `_en_panel`, en el mismo cambio | `test_restringir_bloques.py` | C-7 | A.2 | — |
| 4 | Decidir si ocultar el bloque al solicitante cumple AC2 | ADR-17-01, en `docs/adr/adr-us-17-restringir-bloques.md` (nuevo) | D-2, C-9 | A.5 | — |
| 5 | Mostrar el bloque bloqueado al solicitante, según ADR-17-01 | Observación QA en AC2-003; `src/solicitudes/services.py` | D-2 | A.1 | Media |
| 6 | Listar en el paso 1 los bloqueos del mes que se mira | Observación QA en AC7-001; `src/solicitudes/views.py` | D-4 | A.1 | Media |
| 7 | Limitar el término de un bloqueo | Observación QA en AC1-006; `src/agenda/forms.py` | D-5, R-3 | A.1 | Media |
| 8 | Responder `404` a un identificador que no es un número | Observación QA en AC6-003; `src/agenda/views.py` | D-6 | A.1 | Media |
| 9 | Aceptar solo los tres motivos de AC1 | Observación QA en AC1-005; `src/agenda/forms.py` | D-7 | A.1 | Media |
| 10 | Exigir el `200` y el mensaje de error en cuatro casos | `.md` y `.py`: AC1-005, AC1-006, AC5-002 y AC6-003 | C-4, C-8 | A.2 | — |
| 11 | Preguntar al sistema en `_cubre`; cancelación y motivo en AC4-002 | `.md` y `.py`: AC1-001, AC1-003, AC1-004 y AC4-002 | C-8 | A.2 | — |
| 12 | Agregar AC1-010, AC1-011, AC1-012, AC2-006, AC4-005, AC5-004 y AC7-004 | `.md` y `.py` | C-8, D-3 a D-7 | A.2 | — |
| 13 | Reescribir AC4 con la cancelación ya decidida | `us-17-restringir-bloques.md` | C-9 | A.2 | — |
| 14 | Actualizar el contexto de ADR-G-18 y confirmar «la fecha» de AC6 (ADR-17-02) | `docs/adr/` | C-9 | A.5 | — |
| 15 | Notas y etiquetas de ajuste en 24 tests | `us-17-restringir-bloques.md` | C-1, C-2, C-3 | A.4 | — |
| 16 | Traer al administrador junto con los bloqueos | Observación QA en AC6-001; `src/agenda/models.py` | R-2 | A.1 | Baja |
| 17 | No leer dos veces la jornada al bloquear | Observación QA en AC1-001; `src/agenda/forms.py` | R-1 | A.1 | Baja |
| 18 | Decir el año en los rangos de más de uno, y qué sigue bloqueado al levantar | Observaciones QA en AC1-004 y AC5-001; `src/agenda/models.py` y `views.py` | R-3, R-4 | A.1 | Baja |
| 19 | Responder `404` también al reponer un bloque de la semana | Informe rezagado de US-04; `src/agenda/views.py:458` | D-6 | A.6 | — |
| 20 | Evidencia para P-1, aviso de objetivo tomado de una petición rechazada y escalones recientes | Pendientes de `../qa-metricas` | C-1, C-4, C-5 | B | — |

---

## 9. Referencias

- Ciclo QA: qa-2 (5.4 y 5.5), qa-3, qa-4 y qa-5 (secciones 1 a 3 y 5).
- ADR: ADR-G-18 (aceptado). Propuestos aquí: ADR-17-01 y ADR-17-02.
- Otros informes del ciclo en `de79529`: US-04 (R-1, lectura repetida en la vista semanal; pico de memoria), US-05 (D-1; bloques por área), US-07 y US-14 (pico de memoria), US-12 (D-2, D-3, C-4 y C-9).
- Commits de `main` citados:
  - `e940d8f`, `f357707`, `fb76168`, `dc057b4` (#23), `b7b9a84` (#25), `78208b6` (#27), `124ae67` (#28), `9e699cd`, `09db5d1` (#34);
  - `0036d3b`, `8d11c4c` (#43, con `6531049` en su rama), `e61af05` (#49), `2aa7fc9` (#51), `561bba1` (#53), `d7a12ff` (#54), `72ac1e6` (#50);
  - `fe9d8f1` (#58), `eed76db`, `7770bef` (#65), `5f55e1f` (#68), `758fc2d` (#69), `de79529` (#70).
- Herramienta: `../qa-metricas/src/domain.js`, `../qa-metricas/config.json` y `../qa-metricas/docs/` (P-1).
