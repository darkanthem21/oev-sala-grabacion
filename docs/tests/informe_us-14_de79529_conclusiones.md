# Conclusiones del cruce: informe US-14 (de79529) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-24 |
| Rama | `fix/casos-prueba` (sobre `main` en `de79529`) |
| Informe analizado | `docs/tests/informe_us-14_de79529.md` (26 tests, 66 commits, salud global 95/100, 0 excluidos por etiqueta) |
| Datos crudos | `docs/tests/1-us-14.csv` (7 257 líneas, 20 columnas) |
| Casos documentados | `docs/tests/us-14-bloques-del-personal-de-apoyo.md` |
| Implementación de las pruebas | `src/uso/tests/test_bloques_personal_apoyo.py` |
| Código revisado (solo lectura) | `src/uso/views.py` (`bloques`); `src/uso/services.py` (`bloques_del_dia`, `_tickets`, `_armar`, `_estado`, `buscar`); `src/uso/checkout/permissions.py` (`es_apoyo`); `src/uso/templates/uso/bloques.html` y `_base.html`; `src/uso/static/uso/apoyo.css`; `src/templates/base.html`; `src/agenda/models.py` (`bloqueos_por_fecha`, `primera_fecha_pedible`); `src/agenda/services.py` (`bloquear`); `src/solicitudes/models.py` (`Solicitud.estado_clave`); `src/conftest.py`; `src/utiles_pruebas.py` |
| Motor de salud revisado | `../qa-metricas`: `src/domain.js` y `config.json` |
| Heredado del ciclo anterior | 2 Observaciones QA (AC1-001, AC3-003); 0 Notas `Ajuste de salud:`, 0 `Posible falso positivo:`, 0 `Costo explicado:`, 0 `Depende de ADR` |
| Supuestos | 1. `<hash7>` = `de79529`: coincide con el nombre del informe, con su «Último commit» y con el último commit del CSV. 2. En los N de los ajustes, la subida se cuenta desde el objetivo hasta el último valor. De un salto ajeno que cruza el objetivo solo se cuenta la parte que queda por encima, porque es la única que resta puntos. 3. Las corridas de P1, P2, E3 (en `ca284f5`), E6, E7 y E8 se hicieron en procesos simultáneos (hasta 6), cada uno con su copia y su base en memoria, dentro de un solo turno del `flock`. El prompt (3.1) pide un proceso a la vez; no afecta los resultados, y de esas corridas no se tomó ningún tiempo ni memoria |

Este documento es la única salida del pipeline 3. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta: cada hallazgo lleva su destino y lo aplica el pipeline 4 (`docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`).

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-6)
5. Defectos reales (D-1) y observaciones reales menores (R-1)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-14? Un **falso positivo de salud** es una métrica baja que no se debe a US-14: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Los veredictos y los destinos son los del pipeline 3 del ciclo QA (`docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, sección 10). Cada punto de «Qué hacer» empieza con su destino: A.1 Observación QA, A.2 corrección por código, A.3 `posible_falso_positivo`, A.4 Nota y ajuste de salud, A.5 ADR, A.6 informe rezagado, B pendientes de la herramienta.

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n, con su tipo: FP, X, V, documental u operativo) y cada test las cita. Los defectos reales son D-n y las observaciones reales menores R-n (sección 5).

---

## 2. Resumen

1. **De los 26 tests, 18 están sanos, 6 tienen el resultado real y la salud baja por causas ajenas, y 2 tienen un hallazgo real.** Los 6 con salud FP son AC1-004, AC3-002, AC4-004, AC6-002, AC6-003 y AC7-001. Los 2 con hallazgo son AC3-003 (D-1) y AC1-001 (R-1). No hay tests sin implementar.
2. **Sigue el único defecto real, D-1 (Media): la vista responde `500` con las fechas `9999-12-31` y `0001-01-01`.** E3 lo reproduce fuera de pytest en `de79529` y en `ca284f5`, el commit que creó la vista. La corrección que propone la Observación QA heredada no basta: con `OverflowError` agregado al `except`, la vista sigue en `500` (E6). También sigue R-1 (Baja): cada apertura lee dos veces los bloqueos del día (E1).
3. **Ninguna baja de salud es una regresión de US-14.** Todas son de memoria. La mayor es la de AC3-002 (91): su pico sube 63,7 KB desde el objetivo, y 40,2 KB los traen `09db5d1` y `e61af05`, que cambiaron la página base (C-1).
4. **Salud global: 95 en la herramienta, 95,46 en la reproducción M1 (igual en los 26 tests) y 95,68 prevista tras el consumo.** Sin los artefactos demostrables queda en 96,08. Lo que falta para 100 es casi solo D-1, que entra con 0: los otros 25 tests promedian 99,28.
5. **Ningún test se marca como posible falso positivo, pero cuatro oráculos dejan pasar errores que deberían detectar.** De 11 errores introducidos a propósito, las pruebas detectaron 7 (E7). El más importante es el de AC1-001: dice probar el día según la hora de Santiago, y pasa aunque la vista use la fecha UTC, porque su reloj simulado no entrega la hora en UTC como Django (C-4). Las correcciones propuestas (A.2) detectan los cuatro que faltaban.
6. **Las 2 Observaciones QA heredadas siguen, con cambios.** La de AC3-003 necesita otra corrección y la de AC1-001, las cifras medidas. No había Notas de ajuste ni posibles falsos positivos. Se proponen ajustes nuevos en 4 tests (AC3-002, AC6-002, AC6-003 y AC7-001).
7. **Riesgos operativos.** El CSV no tiene filas ajenas a la medición. En la comprobación de integridad cambió `docs/tests/casos-de-uso.md`, que esta sesión no tocó (C-6).

---

## 3. Método y pruebas realizadas

Las reproducciones E corren en scripts Django propios, fuera de pytest, con SQLite en memoria.

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación en Python del cálculo de `domain.js` (tolerancia, mínimo especial, límite de 0 puntos, puntaje, filas copiadas) con `config.json` | Los 26 tests dan la misma salud que el informe. La global da 95,46, que el informe redondea a 95 |
| M2 | Serie por commit de consultas, tiempo y memoria, y `git diff` de cada commit con saltos | Consultas: `dc057b4`, `23d383d` y `0036d3b` (C-3). Memoria: `09db5d1` y `e61af05` (C-1), bajada en `78208b6` (C-2) y un pico transitorio de 1,83 MB (C-5). Ninguna métrica de tiempo baja de 100 |
| M3 | Tramos de resultado por commit con su mensaje de error | ERROR en los 16 primeros commits (`e940d8f` a `aacc396`). Después, tramos anacrónicos hasta el primer PASSED (C-3). Ningún test vuelve a fallar después de pasar. AC3-003 falla siempre con la misma aserción desde `f6ba198` |
| M4 | Ruido de memoria: 362 pares de fila medida y fila copiada del mismo commit | Pico: mediana 0,37 KB, p90 0,91 KB. Memoria final: mediana 0,37 KB, p90 0,99 KB. Máximo de ambas, 2,65 KB. Ningún par supera el piso de 8 KB de la herramienta |
| M5 | Lectura de los 26 casos, las 26 funciones y el código que ejercitan; script de correspondencia de qa-2, 5.4 | 26 casos, 0 problemas de correspondencia. Fases bien ubicadas. Observaciones en la sección 6 |
| E1 | Las 26 funciones de prueba con un `fases` propio, en `de79529` | Las consultas de los 25 tests que pasan coinciden con el CSV. En AC1-001, la sentencia de `agenda_bloqueo` aparece dos veces entre las 7 de la petición (R-1) |
| E2 | Lo mismo en `f6ba198`, `dc057b4`, `23d383d`, `78208b6`, `2865189` y `0036d3b` | AC1-004 hace 3, 5, 6, 6, 6 y 7 consultas, igual que el CSV. Las sentencias nuevas están en C-3 y R-1 |
| E3 | `GET` a `/apoyo/` con fechas extremas, en `de79529` y en `ca284f5` | `9999-12-31` y `0001-01-01` responden `500` en los dos commits. En `de79529`, los enlaces «Día siguiente» desde `9999-12-30` y «Día anterior» desde `0001-01-02` llevan a ese `500`, y el selector de fecha no tiene `min` ni `max` |
| E4 | Memoria de AC1-004, AC3-002, AC6-002, AC6-003 y AC7-001 en 10 commits, un proceso por test | Reproduce los saltos del CSV. Pico de AC3-002: −59,6 KB en `78208b6` (CSV −57,5), +13,3 en `09db5d1` (+11,7) y +29,3 en `e61af05` (+28,5). El pico de 1,83 MB no se reproduce (C-5) |
| E5 | Situaciones sin caso propio: check-out de un solo bloque, minuto exacto del término, reserva sin confirmar en su propio día, administrador, otros formatos de fecha | Solo el bloque registrado queda «Completado». A las 09:39:59 no se ofrece check-out y a las 09:40:00 sí. La reserva sin confirmar es «No confirmada» desde las 00:00 de su día. El administrador va a `/apoyo/entrar/`. `20270104` y `2027-W01-1` se aceptan |
| E6 | Correcciones aplicadas en copias: (a) `except (ValueError, OverflowError)`; (b) sin enlace fuera del calendario y bloqueos leídos una vez | Con (a), AC3-003 sigue fallando. Con (b) pasan los 26 tests y la vista baja de 7 a 6 consultas. Queda un borde: con un bloqueo de sala hasta `9999-12-31`, esa fecha da `500` aun con (b) |
| E7 | 11 errores introducidos a propósito, uno por copia | Se detectan 7: sin orden, sin filtro de aceptadas, sin correo de respaldo, sin escapar, check-out siempre ofrecido, sin «No confirmada» y sin la clase `cancelada`. No se detectan 4: fecha en UTC, check-out marcado para toda la reserva, y término adelantado o atrasado 15 minutos |
| E8 | Las correcciones A.2 de AC1-001, AC3-004, AC6-002 y AC6-003 en copias, con y sin los 4 errores no detectados | Sobre `de79529` el resultado no cambia (solo falla AC3-003). Cada error hace fallar su caso: UTC a AC1-001, toda la reserva a AC3-004, 15 minutos antes a AC6-003 y 15 después a AC6-002 |
| P1 | Suite `-m us14`, 3 veces | Las 3 veces: 25 pasan y falla AC3-003 («La fecha 9999-12-31 respondió 500»), como en la última columna del informe |
| P2 | La suite con el reloj en sábado 26/12/2026, domingo 27/12 a las 23:50, 31/12, 01/01/2027 a las 00:05 y lunes 01/03/2027 | El mismo resultado las 5 veces: los tests no dependen del día en que corren |

Límites del método:

- Las reproducciones usan SQLite y Python 3.12; la herramienta usa PostgreSQL. Las consultas coinciden. Las duplicadas también, salvo en AC4-004 (3 en SQLite, 2 en el CSV).
- E4 confirma qué commit trae cada salto y su tamaño aproximado. Los N se calculan con el CSV.
- Los 11 errores de E7 son una muestra: no prueban que los oráculos detecten cualquier otro.

---

## 4. Causas transversales

### C-1. La página base creció con otras historias (X)

**Qué pasa.** Casi todos los tests abren `/apoyo/`, que hereda de `src/templates/base.html` y `uso/_base.html`. Dos commits ajenos agrandaron esas plantillas: `09db5d1` (#34, avisos flotantes) y `e61af05` (#49, identidad visual: banda, rol y archivos estáticos). El efecto se acumula en los tests que abren varias páginas, porque la Ejecución se mide sin recolector de basura.

**Tests afectados.** Bajan de 100 por esto AC3-002, AC4-004, AC6-002, AC6-003 y AC7-001. Los que abren una sola página suben de 5 a 7 KB en `e61af05`, bajo la tolerancia de 8 KB.

**Evidencia.** Saltos mayores que la tolerancia (8,2 KB) después de alcanzar el objetivo, en KB:

| Test y métrica | Objetivo | Último | Subida | Parte ajena sobre el objetivo | N |
| --- | --- | --- | --- | --- | --- |
| AC3-002, pico | 359,4 | 423,2 | 63,7 | 11,7 (`09db5d1`) + 28,5 (`e61af05`) = 63 % | 60 |
| AC6-002, pico | 336,3 | 352,5 | 16,1 | 6,2 de los 12,6 de `e61af05` = 38 % | 40 |
| AC6-002, final | 248,1 | 261,7 | 13,6 | 5,4 de los 11,2 de `e61af05` = 40 % | 40 |
| AC6-003, pico | 463,2 | 484,9 | 21,7 | 9,3 de los 19,1 de `e61af05` = 43 % | 40 |
| AC6-003, final | 339,4 | 353,2 | 13,9 | 4,1 de los 9,1 de `e61af05` = 30 % | 30 |
| AC7-001, pico | 347,0 | 367,6 | 20,7 | 8,8 de los 19,7 de `e61af05` = 43 % | 40 |
| AC4-004, pico | 374,8 | 391,0 | 16,3 | 2,1 de los 18,2 de `e61af05` = 13 % | 10, no se ajusta |

El resto de cada subida son pasos menores que la tolerancia, sobre todo entre `d7a12ff` y `9d2b77c` (de 7 a 10 KB en total). E4 reproduce los saltos de `e61af05`.

**Cómo comprobarlo.** Script 12.1 con `memoria_peak_mb`, y `git diff e61af05^1 e61af05 -- src/templates src/uso/templates`.

**Destino.** A.4 en AC3-002, AC6-002, AC6-003 y AC7-001 (Nota `Ajuste de salud:` y etiquetas) y en AC4-004 (Nota `Costo explicado:`, sin etiqueta). Los ajustes de AC6-002, AC6-003 y AC7-001 durarán poco: tienen 22 commits antes y 22 desde `e61af05`, y con un commit más la mediana pasa al nivel nuevo.

### C-2. Un mínimo especial que fijó otra historia (FP)

**Qué pasa.** `78208b6` (#27, US-09) quitó la barra superior de `base.html` y bajó la memoria de esta vista. La herramienta tomó ese nivel como objetivo permanente. La página volvió a su tamaño anterior con `e61af05`, pero el objetivo sigue abajo.

**Tests afectados.** AC1-004 (memoria final) y AC3-002 (pico y final). Son los únicos dos con PASSED antes de `78208b6` que dibujan la página.

**Evidencia.**

| Test y métrica (KB) | Antes (`b7b9a84`) | `78208b6` | `e61af05` | Último | Objetivo |
| --- | --- | --- | --- | --- | --- |
| AC1-004, final | 207,1 | 191,5 | 209,4 | 214,6 | 193,2 |
| AC3-002, pico | 413,0 | 355,5 | 409,9 | 423,2 | 359,4 |
| AC3-002, final | 233,3 | 217,6 | 236,7 | 242,6 | 220,7 |

Con la mediana como objetivo, AC1-004 daría 99,5 en vez de 97,2 y AC3-002, 96,5 en vez de 91,3. E4 reproduce la bajada.

**Cómo comprobarlo.** `git diff 78208b6^1 78208b6 -- src/templates/base.html` y la serie de AC3-002 con el script 12.1.

**Destino.** B: evidencia para que el mínimo especial caduque cuando se revierte la bajada que lo fijó. Es la misma propuesta de `informe_us-02_de79529_conclusiones.md`, sección 7. A.4: Nota `Costo explicado:` en AC1-004 y mención en la Nota de AC3-002; ninguna de las dos memorias finales tiene un salto mayor que la tolerancia, así que no llevan ajuste.

### C-3. Tramos anteriores a la funcionalidad y consultas que exige el criterio (FP y V)

**Qué pasa.** La vista existe desde `ca284f5`, pero con datos de ejemplo. Las pruebas pueden pasar a medida que llegan los modelos:

| Desde | Tests | Qué faltaba |
| --- | --- | --- |
| `f6ba198` | AC1-004, AC1-005, AC3-002 (50 commits PASSED) | `solicitudes.models` con lo que importa el archivo de pruebas |
| `78208b6` | 15 tests (44 commits) | El campo `fecha` de `Solicitud` |
| `124ae67` | AC4-004 (43) | `solicitudes.services.resolver` (US-07) |
| `8d11c4c` | AC5-003 (28) | Que bloquear la sala cancelara la reserva; antes solo avisaba por correo (US-17) |
| `da01bef` | AC5-002 (27) | El estado «No confirmada» (US-03) |
| `72ac1e6` | AC3-004, AC6-001, AC6-004 (17) | `Checkout` sin la columna obligatoria `hora_salida` (US-15 y US-20) |

Dos consultas nuevas son necesarias (V): la de las reservas en `23d383d` (#24, AC1) y la de `Checkout` en `0036d3b` (AC6).

**Tests afectados.** Los 26 en los tramos. La consulta de `0036d3b` sube 19 tests, de +1 a +4 según cuántas veces abren la vista.

**Evidencia.** M3 y E2. La mediana ya absorbió esas consultas: `consultas_db` y `consultas_lectura` dan 100 en los 25 tests que pasan.

**Cómo comprobarlo.** Script 12.2 para los tramos y script 12.1 para las consultas.

**Destino.** Nada: los anacronismos dependen de modelos de otras historias y no bajan la salud. Con 17 commits o más, las ventanas bastan.

### C-4. Oráculos que no detectan cuatro errores (FP del resultado)

**Qué pasa.** E7 introdujo 11 errores y 4 no hicieron fallar ningún test:

- **Fecha en UTC en vez de Santiago.** AC1-001 fija el reloj a las 23:30 para detectarlo, pero `_reloj_en` devuelve una hora en la zona de Santiago. El `timezone.now()` real de Django devuelve UTC, así que con el reloj simulado `now().date()` da el día correcto por casualidad.
- **Un check-out que marca todos los bloques de la reserva.** AC3-004 y AC6-001 a AC6-004 usan reservas de un solo bloque.
- **El término del bloque corrido 15 minutos**, antes o después. AC6-002 y AC6-003 miran a las 10:00 y a las 08:30, lejos de las 09:40.

El código de `main` está bien en los cuatro (E5, E8). Lo que falta es que la prueba avise si se rompe.

**Tests afectados.** AC1-001, AC3-004, AC6-002 y AC6-003.

**Evidencia.** E7 y E8.

**Cómo comprobarlo.** Cambiar `timezone.localdate()` por `timezone.now().date()` en `uso/views.py`, en una copia, y ejecutar AC1-001: pasa.

**Destino.**

- A.2 en AC1-001: que `_reloj_en` termine en `.astimezone(UTC)`, con `from datetime import UTC, datetime, time, timedelta`, y lo mismo en la línea de AC5-003 que asigna `ahora.return_value`. Los guiones no cambian.
- A.2 en AC3-004, en el `.md` y en el `.py`: reemplazar el segundo guion de Setup por «Una reserva confirmada de hace una semana con los bloques de las 08:10 y 09:40, con check-out registrado solo para el de las 08:10.». En el código, una sola `_reserva` con `("08:10", "09:40")`.
- A.2 en AC6-002: el primer guion de Setup pasa a «Reloj del servidor fijado hoy a las 09:41, un minuto después del término del bloque de las 08:10.», con `time(9, 41)`.
- A.2 en AC6-003: el primer guion de Setup pasa a «Reloj del servidor fijado hoy a las 09:39, un minuto antes del término del bloque de las 08:10.», con `time(9, 39)`.
- A.6: otras cinco historias fijan el reloj sin pasarlo a UTC: US-03 (`test_confirmacion_de_reserva.py`), US-04 (`test_panel_de_administrador.py`), US-07 (`test_validacion_de_solicitudes.py`), US-15 (`test_checkout_de_constancia.py`) y US-20 (`test_formulario_de_checkout.py`). Aquí no se comprobó si eso deja pasar algún error. US-09, US-10, US-11, US-12 y US-17 ya usan UTC.

### C-5. Pico transitorio de 1,83 MB (FP)

**Qué pasa.** De `72ac1e6` a `725d165`, la memoria de todos los tests que ya pasaban sube 1,83 MB, y vuelve en `9d2b77c`.

**Tests afectados.** Los 25 que pasan. En AC3-004, AC6-001 y AC6-004 la ventana empieza dentro del pico.

**Evidencia.** Sube igual en AC1-005, que solo redirige. El mismo escalón está en los CSV de 14 de las 15 historias, pero empieza en commits distintos (`561bba1`, `d7a12ff`, `72ac1e6` o `0190b2b`), a veces dentro de una misma historia. E4 no lo reproduce: AC1-004 mide 348,5 KB en `72ac1e6`. No es del código de la vista y no se encontró la causa.

**Cómo comprobarlo.** `memoria_final_mb` de AC1-005 por commit con el script 12.1.

**Destino.** B: evidencia para P-1 (test de control vacío por commit). Sin ajuste: ninguna salud cambia.

### C-6. Integridad y filas del CSV (operativo)

**Qué pasa.** El CSV tiene 7 256 filas de datos, 362 de ellas copiadas, y ninguna es de un commit fuera de la primera línea de `main`. En la huella de integridad cambió `docs/tests/casos-de-uso.md` durante el análisis. Esta sesión no lo tocó: lo cambió otra sesión o el usuario.

**Tests afectados.** Ninguno.

**Evidencia.** Script 12.3 y `sha256sum -c`.

**Cómo comprobarlo.** `git diff -- docs/tests/casos-de-uso.md`.

**Destino.** Nada: es solo un aviso.

---

## 5. Defectos reales y observaciones reales menores

### D-1. La vista responde 500 en los extremos del calendario (Media). Caso AC3-003

**Qué pasa.** Desde `ca284f5` (#10) hasta hoy, `/apoyo/?fecha=9999-12-31` y `/apoyo/?fecha=0001-01-01` responden `500`. Se llega desde la propia interfaz: el enlace «Día siguiente» de `9999-12-30`, el «Día anterior» de `0001-01-02`, o el selector de fecha, que no tiene `min` ni `max`.

**Causa.** En `src/uso/views.py`, `bloques` calcula `fecha - timedelta(days=1)` (línea 41) y `fecha + timedelta(days=1)` (línea 42) al armar el contexto. En `date.min` y `date.max` esas operaciones lanzan `OverflowError`. Están fuera del `try`, que solo cubre `date.fromisoformat`.

**Reproducción.** E3, en `de79529` y en `ca284f5`. En el CSV, la aserción «La fecha 9999-12-31 respondió 500» falla en los 50 commits desde `f6ba198`. Antes el archivo de pruebas no cargaba.

**Corrección.** Depende de ADR-14-03:

- Opción 1 (mostrar ese día): `anterior` es `None` si `fecha == date.min` y `siguiente` es `None` si `fecha == date.max`, y `bloques.html` dibuja cada enlace solo si existe. E6 lo probó: pasan los 26 tests.
- Opción 2 (mostrar hoy): mover el cálculo de los dos días dentro del `try` y atrapar también `OverflowError`.

Agregar `OverflowError` al `except` sin mover el cálculo, como dice la observación actual, no corrige nada (E6). Con la opción 1 queda un borde en `bloqueos_por_fecha` (`src/agenda/models.py`): si un bloqueo de sala llega hasta `9999-12-31`, su `fecha += timedelta(days=1)` también se sale del calendario.

**Impacto.** Es un borde que no expone datos ni afecta el uso diario, pero es un error interno al que se llega con los controles de la página.

**Destino.** A.1 (Media) en AC3-003, con el primer guion actual y los otros tres reescritos con esta causa, corrección e impacto. A.5: agregar en ADR-14-03 que la corrección depende de la opción elegida y el borde de `bloqueos_por_fecha`.

### R-1. Los bloqueos del día se leen dos veces en cada apertura (Baja). Caso AC1-001

**Qué pasa.** Desde `dc057b4` (#23, US-17; commit `a0a92fd` de su rama) hasta hoy, cada apertura de `/apoyo/` ejecuta dos veces la misma lectura de `agenda_bloqueo`. En ese commit AC1-004 pasó de 3 a 5 consultas. Hoy son 7 por apertura, 1 duplicada.

**Causa.** `bloques` (`src/uso/views.py`, línea 45) llama a `bloqueos_por_fecha(fecha, fecha)` para el aviso de sala bloqueada, y `bloques_del_dia` (`src/uso/services.py`, línea 90) la repite para marcar cada bloque.

**Reproducción.** E1 y E5: 7 consultas por apertura, 2 de ellas a `agenda_bloqueo`. E2 la muestra desde `dc057b4`.

**Corrección.** Que la vista lea los bloqueos una vez y los pase a `bloques_del_dia` como argumento.

**Impacto.** Una consulta menos por apertura (de 7 a 6, E6). No cambia lo que se muestra. Afecta a todos los tests que abren la vista, pero no baja su salud, porque la mediana ya la incluye.

**Destino.** A.1 (Baja): mantener la observación en AC1-001 y agregar estas cifras.

---

## 6. Análisis test por test

### AC1: Listado de bloques del día ordenado por hora

#### Caso AC1-001 · Bloques del día en curso

- **Salud:** 100/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`.
- **Veredicto:** Defecto real (observación real menor R-1).
- **Por qué:** muestra solo la reserva de hoy, como pide el criterio, pero la petición lee dos veces los bloqueos: 2 de sus 7 consultas son la misma sentencia (E1). No resta salud porque la duplicada está en toda su ventana.
- **Observaciones de la prueba:** el oráculo no prueba «según la hora de Santiago»: pasa aunque la vista use la fecha UTC (C-4). Su Nota de contexto sigue siendo cierta.
- **Qué hacer:**
  - A.1 (R-1): mantener la Etiqueta Baja y agregar las cifras de la sección 5.
  - A.2: `_reloj_en` debe entregar la hora en UTC (C-4).
- **¿Se descarta con certeza?:** Sí. R-1 se ve sentencia por sentencia, y con el reloj en UTC el caso detecta el error de fecha (E8).

#### Caso AC1-002 · Orden por hora de inicio

- **Salud:** 100/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`.
- **Veredicto:** Sano.
- **Por qué:** registra las reservas en el orden 15:40, 08:10 y 11:10 y espera el orden horario; sin el `sorted` de `bloques_del_dia`, falla (E7). Sus consultas pasan de 6 a 7 en `0036d3b`, por AC6.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC1-003 · Solicitud con varios bloques

- **Salud:** 100/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`.
- **Veredicto:** Sano.
- **Por qué:** intercala el bloque de Luis entre los dos de Rosa, así que detecta tanto una fila agrupada como un orden por solicitud (E7). Su pico va de 311 a 330 KB en 44 commits, sin ningún paso sobre la tolerancia fuera del pico de C-5.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC1-004 · Día sin reservas

- **Salud:** 97/100 (`memoria_final_mb` 73, `memoria_peak_mb` 99).
- **Resultado:** PASSED en 50 commits, desde `f6ba198`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** el objetivo de la memoria final (193,2 KB) lo fijó la bajada de US-09 en `78208b6` (C-2). Desde ahí sube 21,4 KB en pasos pequeños: +6,0 en `0036d3b`, que es necesario, +5,5 en `e61af05`, +3,0 en `09db5d1` y unos 4 entre `d7a12ff` y `9d2b77c`. Ninguno supera la tolerancia de 8,2 KB.
- **Observaciones de la prueba:** Ninguna. Es el caso donde mejor se ve la historia de las consultas: 3, 5, 6 y 7.
- **Qué hacer:**
  - A.4: Nota sin etiqueta: «Costo explicado: `memoria_final_mb` sube 21 KB desde el mínimo que dejó `78208b6` (US-09), en pasos menores que la tolerancia, casi todos de la página base. No lleva ajuste porque ningún salto ajeno supera la tolerancia.».
  - B: mínimo especial fijado por una bajada ajena que se revirtió (C-2).
- **¿Se descarta con certeza?:** Sí que no es una regresión: con la mediana como objetivo daría 99,5, y E4 reproduce la bajada de `78208b6`.

#### Caso AC1-005 · Acceso restringido

- **Salud:** 100/100.
- **Resultado:** PASSED en 50 commits, desde `f6ba198`.
- **Veredicto:** Sano.
- **Por qué:** las tres peticiones redirigen antes de dibujar la página. Por eso hace 6 consultas en toda su historia y su memoria es la misma al principio y al final (142,8 KB).
- **Observaciones de la prueba:** no incluye al administrador, que hoy también va a `/apoyo/entrar/` (E5). Si debe entrar lo decide ADR-G-20 (Propuesto), que ya lo recoge.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

### AC2: Datos de cada bloque

#### Caso AC2-001 · Presencia y semántica de los datos

- **Salud:** 100/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`.
- **Veredicto:** Sano.
- **Por qué:** compara los seis encabezados y los cuatro datos con literales. Lee cada celda por su encabezado, así que una columna cambiada de lugar también lo haría fallar.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC2-002 · Coherencia con la solicitud

- **Salud:** 100/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`.
- **Veredicto:** Sano.
- **Por qué:** las dos reservas difieren en persona, área y cantidad, de modo que cualquier mezcla entre filas cambia el resultado. Hace las mismas 7 consultas que un día con una sola reserva: la lista no agrega consultas por fila.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC2-003 · Solicitante sin nombre

- **Salud:** 100/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`.
- **Veredicto:** Sano.
- **Por qué:** es el único caso con una cuenta sin nombre, y el único que falla si `_tickets` deja de usar el correo como respaldo (E7).
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC2-004 · Caracteres maliciosos

- **Salud:** 100/100 (`memoria_final_mb` 98; el promedio, 99,8, se redondea).
- **Resultado:** PASSED en 44 commits, desde `78208b6`.
- **Veredicto:** Sano.
- **Por qué:** falla si el nombre se dibuja sin escapar (E7). Su memoria final queda 9,2 KB sobre la mediana, 1 KB más que la tolerancia, por pasos menores de la página base.
- **Observaciones de la prueba:** Ninguna. Revisa el HTML crudo y además el texto que ve el usuario.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

### AC3: Consulta de otros días

#### Caso AC3-001 · Consulta de un día próximo

- **Salud:** 100/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`.
- **Veredicto:** Sano.
- **Por qué:** pone una reserva hoy y otra en la fecha pedida, y exige que solo se vea la segunda. El título esperado se arma con nombres escritos en la prueba, no con el formato del código.
- **Observaciones de la prueba:** Ninguna. Da lo mismo en fin de semana y en cambio de año (P2).
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-002 · Navegación entre días

- **Salud:** 91/100 (`memoria_peak_mb` 38, `memoria_final_mb` 75). Con ajuste: 95/100.
- **Resultado:** PASSED en 50 commits, desde `f6ba198`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** abre tres páginas y su pico acumula tres veces lo que crece la página base. Desde el mínimo de `78208b6` sube 63,7 KB, de los que 11,7 llegan con `09db5d1` y 28,5 con `e61af05` (C-1). La memoria final sube 21,9 KB sin ningún salto sobre la tolerancia (C-2).
- **Observaciones de la prueba:** Ninguna. Usa fechas fijas, incluido un año bisiesto.
- **Qué hacer:**
  - A.4: `memoria_peak_mb:sum_60` (40,2 de 63,7 KB = 63 %), con una Nota `Ajuste de salud:` que nombre `09db5d1` y `e61af05`. La Nota dice también que `memoria_final_mb` no se ajusta, y que la etiqueta se quita cuando la métrica dé 100 sin ella.
  - B: mínimo especial fijado por una bajada ajena que se revirtió (C-2).
- **¿Se descarta con certeza?:** Sí para los dos saltos, que E4 reproduce con tamaños parecidos (+13,3 y +29,3 KB). El resto son pasos bajo la tolerancia y por eso sigue restando.

#### Caso AC3-003 · Fecha inválida

- **Salud:** 0/100 (sin ninguna repetición PASSED).
- **Resultado:** nunca pasa. FAILED en 50 commits, desde `f6ba198`, siempre con «La fecha 9999-12-31 respondió 500».
- **Veredicto:** Defecto real (D-1, Media).
- **Por qué:** las cuatro fechas mal formadas se resuelven bien; fallan solo las dos extremas, por el cálculo del día vecino. No lleva `sin_implementacion`: es la misma aserción del oráculo en todos los commits donde el archivo carga.
- **Observaciones de la prueba:** solo exige `200` en las fechas extremas porque no está decidido qué se muestra. Su Nota lo dice, pero no nombra el ADR. Los formatos compactos (`20270104`, `2027-W01-1`) se aceptan y ningún caso los cubre: también depende de ADR-14-03.
- **Qué hacer:**
  - A.1 (D-1): mantener la Etiqueta Media y reescribir la causa, la corrección y el impacto.
  - A.4: agregar a la Nota «Depende de ADR-14-03. Cuando se decida, el caso agrega qué día se muestra en las fechas extremas y qué pasa con los formatos compactos.».
  - A.5: completar ADR-14-03 (D-1).
- **¿Se descarta con certeza?:** Sí: se reprodujo fuera de pytest en dos commits, y con la corrección el caso pasa (E6).

#### Caso AC3-004 · Consulta de un día pasado

- **Salud:** 100/100.
- **Resultado:** PASSED en 17 commits, desde `72ac1e6`. Antes no se podía crear el check-out: sin modelo hasta `2865189` y con `hora_salida` obligatoria desde `0036d3b`.
- **Veredicto:** Sano.
- **Por qué:** distingue el bloque registrado del que falta en el mismo día. Con 7 consultas constantes, la única variación de su ventana es la bajada del pico de C-5 en `9d2b77c`.
- **Observaciones de la prueba:** los dos bloques son de reservas distintas, así que no detecta un check-out que marque la reserva completa (C-4). El código lo hace bien (E5).
- **Qué hacer:**
  - A.2: usar una sola reserva con dos bloques (C-4).
- **¿Se descarta con certeza?:** Sí.

### AC4: Solo reservas aprobadas o confirmadas

#### Caso AC4-001 · Reservas aprobadas y confirmadas

- **Salud:** 100/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`.
- **Veredicto:** Sano.
- **Por qué:** cubre los tres estados vigentes en una sola lectura, con los textos que fija el criterio («Aprobada» para las dos aceptadas sin confirmar).
- **Observaciones de la prueba:** Ninguna. Su Nota coincide con `ESTADOS` en `uso/services.py`.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-002 · Pendientes excluidas

- **Salud:** 100/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`.
- **Veredicto:** Sano.
- **Por qué:** la pendiente de Luis comparte fecha y bloque con la aprobada de Rosa; sin el filtro por estado aparecería en la lista, y el caso falla (E7).
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-003 · Rechazadas o retiradas excluidas

- **Salud:** 100/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`.
- **Veredicto:** Sano.
- **Por qué:** exige a la vez la lista vacía y el aviso de día sin reservas, así que una página rota no lo haría pasar. También detecta la falta del filtro (E7).
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-004 · Aparición al aprobarse

- **Salud:** 99/100 (`memoria_peak_mb` 91, `memoria_final_mb` 96).
- **Resultado:** PASSED en 43 commits, desde `124ae67`, cuando llega `resolver`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** su pico queda 16,3 KB sobre la mediana. Solo 2,1 KB son la parte de `e61af05` que supera el objetivo (13 %); el resto son pasos pequeños posteriores. Sus consultas suben de 21 a 23 en `0036d3b`, una por cada lectura de la vista, y ya están absorbidas.
- **Observaciones de la prueba:** Ninguna. Aprobar en Ejecución es la acción bajo prueba, como dice su Nota.
- **Qué hacer:**
  - A.4: Nota sin etiqueta: «Costo explicado: la memoria sube 16 KB (pico) y 11 KB (final) sobre la mediana, por la página base (`e61af05`) y pasos menores que la tolerancia. La parte ajena sobre el objetivo es del 13 %, menor que el 20 %, y no se ajusta.».
- **¿Se descarta con certeza?:** Sí que no es una regresión de US-14: ningún salto suyo coincide con un cambio propio de la vista. El origen de cada paso pequeño no se puede separar.

### AC5: Reservas canceladas

#### Caso AC5-001 · Reserva cancelada por el solicitante

- **Salud:** 100/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`.
- **Veredicto:** Sano.
- **Por qué:** compara una cancelada y una vigente, ambas terminadas: la ausencia de check-out solo puede deberse a la cancelación. Falla si se pierde la clase `cancelada` (E7).
- **Observaciones de la prueba:** comprueba la clase, no el tachado; el estilo existe en `apoyo.css`, y ADR-G-13 ya recoge ese límite.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC5-002 · Reserva no confirmada a tiempo

- **Salud:** 100/100.
- **Resultado:** PASSED en 27 commits, desde `da01bef`. Entre `78208b6` y `8d11c4c` falla con `'Aprobada' == 'No confirmada'`, porque el estado llegó con US-03.
- **Veredicto:** Sano.
- **Por qué:** es el único caso que falla si se quita la regla de «No confirmada» (E7). Toda su ventana hace 7 consultas.
- **Observaciones de la prueba:** solo prueba una reserva de ayer. En su propio día, la vista la marca «No confirmada» desde las 00:00, también si nunca se habilitó su confirmación (E5). ADR-14-04 (Propuesto) debe decidir si es correcto.
- **Qué hacer:**
  - A.4: Nota «Depende de ADR-14-04. Según la decisión, el caso agrega la reserva sin confirmar durante su propio día, con el reloj fijado.».
  - A.5: agregar a ADR-14-04 que la regla vale igual para la reserva aceptada sin confirmación habilitada (auditoría de US-14 en `de79529`).
- **¿Se descarta con certeza?:** Sí para la reserva de un día anterior.

#### Caso AC5-003 · Reserva cancelada por un bloqueo

- **Salud:** 100/100.
- **Resultado:** PASSED en 28 commits, desde `8d11c4c`. Entre `78208b6` y `0036d3b` falla porque `bloquear` solo avisaba y no cancelaba la reserva.
- **Veredicto:** Sano.
- **Por qué:** comprueba el efecto completo: reserva cancelada, una sola fila tachada, la nota «Sala bloqueada» y el aviso general. Mantiene 14 consultas y 2 escrituras desde su primer PASSED.
- **Observaciones de la prueba:** Ninguna. Bloquear en Ejecución es la acción bajo prueba, como dice su Nota.
- **Qué hacer:**
  - A.2: pasar a UTC también la hora que asigna a `ahora.return_value` (C-4). No cambia su resultado (E8).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC5-004 · Bloque cancelado y vuelto a aprobar

- **Salud:** 100/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`.
- **Veredicto:** Sano.
- **Por qué:** pone las dos reservas en el mismo bloque y busca cada fila por persona, de modo que no depende de cuál se dibuje primero. Exige exactamente dos filas.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

### AC6: Estado del check-out de cada bloque

#### Caso AC6-001 · Bloque con check-out completado

- **Salud:** 100/100.
- **Resultado:** PASSED en 17 commits, desde `72ac1e6`.
- **Veredicto:** Sano.
- **Por qué:** sigue el enlace real de la fila y comprueba el registro, no solo la etiqueta. Sus 14 consultas se reparten entre la vista de US-14 (7) y el detalle de US-15 (7), y no han cambiado.
- **Observaciones de la prueba:** mide el detalle de US-15 en Ejecución. Es parte de la acción que el caso describe, y su Nota lo explica.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC6-002 · Bloque terminado sin check-out

- **Salud:** 98/100 (`memoria_peak_mb` 91, `memoria_final_mb` 91). Con ajuste: 99/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** abre la vista dos veces, y `e61af05` le sumó 12,6 KB de pico y 11,2 de memoria final. La mediana cae en medio de ese salto, así que 6,2 y 5,4 KB quedan por encima del objetivo.
- **Observaciones de la prueba:** mira a las 10:00, 20 minutos después del término: no detecta un término atrasado 15 minutos (C-4).
- **Qué hacer:**
  - A.4: `memoria_peak_mb:sum_40` (6,2 de 16,1 KB = 38 %) y `memoria_final_mb:sum_40` (5,4 de 13,6 KB = 40 %), con una Nota `Ajuste de salud:` que nombre `e61af05`.
  - A.2: fijar el reloj a las 09:41 (C-4).
- **¿Se descarta con certeza?:** Sí: E4 reproduce el salto (+13,0 y +11,7 KB) y `e61af05` no toca la lógica de la vista.

#### Caso AC6-003 · Bloque aún no terminado

- **Salud:** 98/100 (`memoria_peak_mb` 88, `memoria_final_mb` 93). Con ajuste: 99/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** hace cuatro peticiones, dos a la vista y dos al check-out directo. `e61af05` le sumó 19,1 KB de pico y 9,1 de memoria final, con 9,3 y 4,1 KB sobre el objetivo. Sus consultas subieron de 20 a 24 en `0036d3b`, una por petición, y están absorbidas.
- **Observaciones de la prueba:** mira a las 08:30, 70 minutos antes del término: no detecta un término adelantado 15 minutos (C-4). Sí detecta un check-out siempre abierto (E7).
- **Qué hacer:**
  - A.4: `memoria_peak_mb:sum_40` (9,3 de 21,7 KB = 43 %) y `memoria_final_mb:sum_30` (4,1 de 13,9 KB = 30 %), con una Nota `Ajuste de salud:` que nombre `e61af05`.
  - A.2: fijar el reloj a las 09:39 (C-4).
- **¿Se descarta con certeza?:** Sí: E4 da +19,2 y +8,9 KB en el mismo commit.

#### Caso AC6-004 · Estado compartido entre el personal

- **Salud:** 100/100.
- **Resultado:** PASSED en 17 commits, desde `72ac1e6`.
- **Veredicto:** Sano.
- **Por qué:** registra con una cuenta y lee con otra, cada una con su sesión. Es lo que habría fallado con el diseño anterior a `0036d3b`, que guardaba el check-out en la sesión.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

### AC7: Asignación de los bloques al personal de apoyo

#### Caso AC7-001 · Todo el personal ve todos los bloques

- **Salud:** 99/100 (`memoria_peak_mb` 86).
- **Resultado:** PASSED en 44 commits, desde `78208b6`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** abre la vista con dos cuentas. Su pico subió 19,7 KB en `e61af05`, de los que 8,8 superan el objetivo. La memoria final, que no acumula las dos páginas, queda en 100.
- **Observaciones de la prueba:** Ninguna. Coincide con ADR-14-01 (Aceptado) y su Nota sigue siendo cierta.
- **Qué hacer:**
  - A.4: `memoria_peak_mb:sum_40` (8,8 de 20,7 KB = 43 %), con una Nota `Ajuste de salud:` que nombre `e61af05`. La salud sigue en 99 (de 98,6 a 99,2).
- **¿Se descarta con certeza?:** Sí: E4 reproduce el salto (+20,1 KB).

---

## 7. Salud global recalculada

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (sin correcciones) | 26 | 95 |
| Reproducción M1 | 26 | 95,46 (el informe redondea) |
| Previsión tras el consumo: ajustes de AC3-002, AC6-002, AC6-003 y AC7-001; ninguna exclusión | 26 | 95,68 |
| Sin C-1 (series sin los saltos de `09db5d1` y `e61af05`) | 26 | 95,99 |
| Sin C-1 ni C-2 (además, la mediana como objetivo de la memoria) | 26 | 96,08 |

Tests que siguen bajo 100 en el último escenario:

| Test | Salud | Causa restante |
| --- | --- | --- |
| AC3-003 | 0 | D-1 |
| AC4-004 | 99,4 | Pasos de memoria menores que la tolerancia |
| AC3-002 | 99,5 | Lo mismo, en tres páginas |
| AC6-003 | 99,5 | Lo mismo, en cuatro peticiones |
| AC7-001 | 99,7 | Lo mismo, en dos páginas |
| AC6-002 | 99,9 | Lo mismo, en dos páginas |

Con D-1 corregido, la global pasaría de 99. AC3-003 empezaría entonces con una ventana corta: su salud será 100 por construcción en los primeros commits.

**Lo que esto dice de la herramienta.**

- B: el mínimo especial no caduca cuando se revierte la bajada que lo fijó. En AC3-002 y AC1-004 lo fijó US-09 en `78208b6`, y la página volvió a su tamaño en `e61af05` (C-2). Se suma a la evidencia de US-02.
- B: evidencia para P-1. El pico de 1,83 MB afecta a los 25 tests que pasan y a 14 de las 15 historias, empieza en commits distintos según el test y no se reproduce fuera del runner (C-5).
- B: el informe Markdown no muestra la marca ⤴ de los escalones que la mediana ya absorbió. En 17 tests de US-14 la consulta de `0036d3b` queda como escalón persistente y el informe no lo dice. US-03 ya lo propone.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Destino | Prioridad |
| --- | --- | --- | --- | --- | --- |
| 1 | Reescribir la Observación QA: el cálculo del día vecino está fuera del `try` y agregar `OverflowError` al `except` no basta | `.md`, AC3-003 | D-1 | A.1 | Media |
| 2 | Decidir qué muestran las fechas extremas y los formatos compactos; agregar el borde de `bloqueos_por_fecha` | ADR-14-03 | D-1 | A.5 | Media |
| 3 | Reloj simulado en UTC | `.py`: `_reloj_en` y AC5-003 | C-4, oráculo de AC1-001 | A.2 | Media |
| 4 | Una sola reserva con dos bloques y un check-out | `.md` y `.py`, AC3-004 | C-4 | A.2 | Media |
| 5 | Mantener la Observación QA y agregar las cifras medidas | `.md`, AC1-001 | R-1 | A.1 | Baja |
| 6 | Relojes a las 09:41 y a las 09:39 | `.md` y `.py`, AC6-002 y AC6-003 | C-4 | A.2 | Baja |
| 7 | `memoria_peak_mb:sum_60` y su Nota | `.md`, AC3-002 | C-1 | A.4 | Baja |
| 8 | `memoria_peak_mb:sum_40` y `memoria_final_mb:sum_40`; `memoria_peak_mb:sum_40` y `memoria_final_mb:sum_30`; `memoria_peak_mb:sum_40`, con sus Notas | `.md`, AC6-002, AC6-003 y AC7-001 | C-1 | A.4 | Baja |
| 9 | Notas `Costo explicado:` sin etiqueta | `.md`, AC1-004 y AC4-004 | C-1, C-2 | A.4 | Baja |
| 10 | Notas `Depende de ADR-14-03.` y `Depende de ADR-14-04.` | `.md`, AC3-003 y AC5-002 | Casos abiertos | A.4 | Baja |
| 11 | Agregar que la regla vale también sin confirmación habilitada | ADR-14-04 | AC5-002 | A.5 | Baja |
| 12 | Revisar el reloj simulado de US-03, US-04, US-07, US-15 y US-20 | Pruebas de esas historias | C-4 | A.6 | Media |
| 13 | Evidencia: mínimo especial que no caduca, pico global (P-1) y ⤴ en el Markdown | `../qa-metricas/docs/pendientes-calculo-de-salud.md` | C-2, C-5 | B | Baja |

---

## 9. Referencias

- Ciclo QA: qa-1 (6.3, 7.2, 7.3 y 8.4 a 8.6), qa-2 (sección 5), qa-3, qa-4 y qa-5 (secciones 1 a 3 y 5).
- ADR: ADR-14-01, ADR-14-02, ADR-14-03 y ADR-14-04; ADR-G-13 y ADR-G-20.
- Otros informes del ciclo en `de79529`: US-02 (mínimo especial), US-03 (marca ⤴), US-04, US-05 y US-07 (pico global de memoria).
- Commits de `main` citados:
  - `e940d8f`, `aacc396` (#18), `ca284f5` (#10), `f6ba198` (#19), `dc057b4` (#23, con `a0a92fd` en su rama), `23d383d` (#24), `b7b9a84` (#25), `78208b6` (#27), `124ae67` (#28);
  - `09db5d1` (#34), `2865189` (#42), `0036d3b` («Primer borrador», sin PR), `8d11c4c` (#43), `da01bef` (#44), `e61af05` (#49);
  - `561bba1` (#53), `d7a12ff` (#54), `72ac1e6` (#50), `0190b2b` (#55), `725d165` (#56), `9d2b77c` (#57), `de79529` (#70).
- Herramienta: `../qa-metricas/src/domain.js` (`analyze`, `scoreMetric`, `toleranciaRuido`, `minimoEspecialDe`, `limiteCeroDe`, `puntajeEvolutivo`, `escalonPersistenteDe`, `aplicarAjusteSaludAPuntaje`), `../qa-metricas/config.json` y `../qa-metricas/docs/pendientes-calculo-de-salud.md` (P-1).
