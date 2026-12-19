# Conclusiones del cruce: informe US-15 (d9c19fc) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-19 |
| Rama | `fix/casos-prueba` (sobre `main` en `d9c19fc`) |
| Informe analizado | `docs/tests/informe_us-15_d9c19fc.md` (34 tests, 62 commits, salud global 70/100, 0 omitidos) |
| Datos crudos | `docs/tests/1-us-15.csv` (8 670 líneas, 20 columnas) |
| Casos documentados | `docs/tests/us-15-checkout-de-constancia.md` |
| Implementación de las pruebas | `src/uso/checkout/tests/test_checkout_de_constancia.py` (último cambio en `5027214`, 2026-12-18, anterior a la corrida del runner) |
| Código revisado (solo lectura) | `src/uso/checkout/views.py`, `models.py`, `forms.py`, `services.py`, `permissions.py`, plantillas `reporte.html` y `uso/bloques.html`; `src/uso/services.py` (`buscar`, `historial_personas`, `detalle_de`); `src/solicitudes/models.py` (`inasistencias()`, `estado_clave`); `src/oev/settings.py`; `src/conftest.py`; `features/runner/pytest_history_oev.sh` |
| Motor de salud revisado | repositorio `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`); último commit `c713343`, sin cambios en el motor |

Este documento es la única salida del análisis. No modifica el `.md` de la historia, el `.py`, el CSV, el informe de la herramienta ni los ADR. Por eso no usa el formato de los documentos de pruebas: lo que aquí se propone cambiar en esos archivos queda como recomendación.

Supuestos tomados sin consultar (el encargo pedía no hacer preguntas):

- **S-1.** El código de la aplicación revisado es el de la rama, que coincide con `main` en todo `src/` salvo `src/uso/checkout/README.md` (documentación).
- **S-2.** `72ac1e6` (PR #50, "Modificar el formulario de check-out", antes US-20) se trata como código de US-15, porque `91a84e5` movió US-20 y sus ADR a US-15.
- **S-3.** La prioridad de D-2 se propone como Alta siguiendo la letra del protocolo 9.1 ("falta una funcionalidad que el criterio exige"). El protocolo pide confirmar con el responsable antes de marcar Alta.
- **S-4.** "Reserva aprobada o confirmada" (AC1-001) se lee como la reserva aceptada y confirmada. AC1-004 excluye las no confirmadas, y el código hace lo mismo.

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-14)
5. Defectos reales (D-1 y D-2) y observación real menor (R-1)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-15? Un **falso positivo de salud** es una métrica baja que no se debe a US-15: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Veredictos usados:

| Veredicto | Significado |
| --- | --- |
| **Sano** | Resultado real y salud real (100 o casi). |
| **Resultado real, salud FP** | El test prueba lo que dice, pero la salud baja por causas ajenas a US-15 o por artefactos de medición. |
| **Defecto real** | El test falla y el defecto se confirmó por una segunda vía (protocolo 7.4). |
| **No implementado** | Test en `skip` en todos los commits donde puede correr: la funcionalidad no existe. Su 0 no es un defecto. |
| **Posible FP del resultado** | El test pasa, pero su oráculo es débil, repite la implementación o no puede fallar. |

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n) y cada test las cita. Los códigos R, X, V y FP son los del protocolo QA, sección 7.1.

Cada caso de la sección 6 tiene siete campos:

- **Salud:** la del informe y las métricas bajo 100, con su puntaje.
- **Resultado:** en cuántos commits pasa y desde cuál.
- **Veredicto.**
- **Por qué:** con los commits y las cifras de ese test.
- **Observaciones de la prueba:** oráculo, fase y alcance.
- **Qué hacer.**
- **¿Se descarta con certeza?**

---

## 2. Resumen

1. **Los 34 tests se reparten así:**
   - 4 fallan por defectos reales: AC6-001, AC6-003, AC6-004 y AC7-002.
   - 4 no están implementados: AC8-001 a AC8-004.
   - 26 pasan. De ellos, 9 están sanos, 13 tienen el resultado real y la salud FP, y 4 son posibles falsos positivos del resultado.
2. **Dos defectos reales, los dos de prioridad Alta, confirmados fuera de pytest:**
   - **D-1:** la ausencia marcada en el check-out no cuenta como inasistencia en ninguna parte del sistema. No aparece en `Solicitud.objects.inasistencias()`, en el total de sanciones, en el detalle de la persona ni en el historial del solicitante. Es AC6-001, AC6-003 y AC6-004 (E1). ADR-G-05 ya lo anticipaba.
   - **D-2:** ninguna vista muestra al administrador los bloques terminados sin check-out. Es AC7-002 (E2: 42 vistas de administración recorridas).
3. **Ninguna baja de salud de los 26 tests que pasan se debe a una regresión de US-15.** Las 13 bajas son solo de memoria. Las métricas de tiempo y de consultas están en 100 en los 26 tests.
   - Las bajas se explican por la tolerancia de memoria, de 0,8 a 2,2 KB, que es más estrecha que el ruido medido, con un p90 de 5,1 KB (C-1).
   - También pesa la carga perezosa de una sola vez que cae dentro de Ejecución en cada proceso (C-2): plugins de PIL, compilación de plantillas y middleware del cliente de pruebas.
   - Los escalones vienen de `0190b2b` (PR #55), `9d2b77c` (PR #57) y `fe9d8f1` (PR #58).
4. **El único cambio real de costo quedó oculto por la mediana (C-3).** En `72ac1e6` (PR #50) cada envío completo pasa de 19 a 31 sentencias: +9 `INSERT` por pregunta y un `SAVEPOINT` anidado (E3). Además sube el tiempo +0,03 a 0,04 s y la memoria +1,3 a 1,5 MB.
   - El cambio es esperado (V): guarda las respuestas por pregunta que exige AC4-004.
   - La forma de guardarlas es la observación real menor R-1 (Baja).
   - La herramienta no lo muestra: como ya hay más commits después del escalón que antes, la mediana quedó sobre él. Si el informe hubiera terminado en `69c938b`, cinco tests habrían salido entre 40 y 50 con `consultas_db` en 0.
5. **La hipótesis heredada de US-01 sobre `SAVEPOINT`/`RELEASE` de US-08 (`2aa7fc9`) no se cumple en US-15.** No hay salto en ese commit y ninguna Ejecución guarda un `Usuario` (C-4). Las demás hipótesis heredadas se confirmaron con datos propios (sección 3).
6. **El 70/100 global no es comparable con el protocolo.** La herramienta ya no excluye los tests sin PASSED (`c7d06e8`), así que los 4 de AC8 cuentan 0 (C-10).
   - Con la regla del protocolo (excluir los 4 no implementados y dejar los 4 defectos en 0), la salud global es **79,6**.
   - Sin las métricas de memoria, los 26 tests que pasan quedan todos en 100.
7. **Cuatro tests que pasan pueden ser falsos positivos del resultado:**
   - AC6-002 no puede fallar mientras exista D-1 (E10).
   - AC4-003 acepta `403` o `404` y calcula el plazo desde la propia implementación.
   - AC7-003 verifica la mitad del administrador por presencia en el historial, no por el fin de un señalamiento que no existe (D-2).
   - AC7-004 solo verifica ausencias, así que pasaría con una tabla vacía.
8. **Huecos de cobertura en reglas que el código sí cumple** (E6, E9):
   - foto final obligatoria (ADR-15-02 se la asigna a AC3-001, que no la prueba);
   - mínimo de las observaciones finales;
   - aceptación de JPEG y WebP;
   - acceso a las fotos de integridad;
   - bordes exactos del término del bloque y del plazo de 10 minutos.
9. **Riesgo operativo:** el `conftest.py` reescribe el CSV si sus columnas no coinciden con las 19 que conoce, y el CSV tiene 20 (C-12). Se confirmó en la copia de trabajo: tras P1 el CSV quedó con 34 filas y 19 columnas. Los CSV del repositorio no se tocaron (`sha256sum -c` OK).

---

## 3. Método y pruebas realizadas

Todas las ejecuciones se hicieron en copias dentro del espacio temporal: una copia con `rsync` del repositorio y extracciones con `git archive` de `d7a12ff`, `72ac1e6`, `0190b2b`, `725d165` y `9d2b77c`. Usaron SQLite en memoria (`DB_ENGINE=sqlite3`) y no se ejecutó nada dentro del repositorio.

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación del motor de salud de `qa-metricas` sobre el CSV: `scoreMetric` con mediana o `min_especial`, `toleranciaRuido`, promedio de 10 métricas, mínimo para tiempo y mediana para conteos y memoria | Los 34 tests dan la misma salud que el informe. La global da 70,24 y el informe 70 (redondeo). AC1-002 da 100 con `memoria_final_mb` en 97 (promedio 99,7). |
| M2 | Serie por commit de cada métrica y clasificación de los saltos (R, X, V, FP) | Único salto de conteos en `72ac1e6`: +11 o +12 consultas, +9 escrituras y 0 o +1 lectura en los 6 tests con historia previa que envían el formulario completo; AC4-004 −1. Saltos de memoria globales en `e61af05`, `0190b2b`, `725d165`, `9d2b77c` y `fe9d8f1` (C-1). Sin salto en `2aa7fc9` (C-4). |
| M3 | Tramos de resultado por commit, con el mensaje de error de cada tramo | Cuatro tramos (C-9). Los fallos persistentes del oráculo de AC6-001, AC6-003, AC6-004 y AC7-002 se confirmaron. La primera ventana de PASSED varía entre 13 y 24 commits. |
| M4 | Ruido de memoria sobre código idéntico: 169 pares de filas con muestra real y muestra copiada del mismo commit | Pico: mediana 1,02 KB, p90 5,12 KB, máximo 8,19 KB, 53 pares iguales. Final: 1,02, 4,10 y 8,19 KB, 48 pares iguales. La memoria se midió en una sola repetición en los 754 grupos (test, commit) reales. |
| M5 | Lectura completa de los 34 casos del `.md`, de las 34 funciones del `.py`, del código de `main` citado arriba y de los ADR de US-15 y generales | Observaciones de oráculo, fase y alcance en cada test (sección 6). |
| E1 | Script Django independiente de pytest: `POST asistencia=no` sobre una reserva confirmada de ayer y lectura de todas las vistas de inasistencias | `302`, `Checkout.asistio=False`. `inasistencias()` vacío, total para sancionar 0, `detalle_de` sin eventos. El historial del solicitante muestra "Confirmada" sin la palabra inasistencia. Con una reserva de 2 bloques quedan 2 check-outs y 0 inasistencias. Control: una no confirmada de ayer sí se cuenta. |
| E2 | Mismo script, con sesión de administrador sobre un bloque de ayer sin check-out | `GET /apoyo/?fecha=…` da `302` a `/apoyo/entrar/`. El historial da `200`, pero sin Rosa. El personal de apoyo sí ve a Rosa y "Hacer check-out". Se recorrieron las 42 vistas HTML del administrador que responden `200`: solo `/configuracion/usuarios/` muestra a Rosa, sin marca de pendiente. `/configuracion/sanciones/` responde `500` en SQLite (límite, ver abajo). |
| E3 | Un envío completo (`_envio()` + `POST` + `Checkout.get`) en `d7a12ff`, `72ac1e6` y `d9c19fc`, registrando las sentencias | `d7a12ff`: 19 sentencias, 13 `SELECT` y 2 `INSERT`. `72ac1e6` y `d9c19fc`: 31 sentencias, 14 `SELECT`, 11 `INSERT` (9 en `uso_respuestacheckout`), `SAVEPOINT` y `RELEASE`. La ayuda `_envio()` hace sola 1 `SELECT`, y su primer `cargar()` inserta la fila de `FormularioCheckout` dentro de Ejecución. |
| E3b | Detalle de los `SELECT` de E3 por tabla | El `SELECT` extra es la lectura `registro = Checkout…first()` al inicio de la vista. `buscar` corre dos veces y `uso_checkout` se lee tres veces. |
| E4 | Envío rechazado como el de AC2-002, en un proceso nuevo con el calentamiento del `conftest.py`, midiendo con `tracemalloc` | En frío, `d7a12ff` da 1,238 MB de pico y 0,539 de final; `d9c19fc` da 2,629 y 1,826. La "importación de módulos" retenida pasa de 243 a 1 503 KB (`PIL/TiffImagePlugin.py`, `PIL/PdfParser.py`). En caliente: 0,692 y 0,011 MB frente a 0,800 y 0,011. |
| E4b | E4 en `72ac1e6`, `0190b2b`, `725d165` y `9d2b77c`, dos veces cada uno | En caliente es plano: pico de 0,798 a 0,801 MB, final de 0,011 a 0,012. En frío da de 2,668 a 2,675 MB, y 2,630 en `9d2b77c` (−44 KB, que no coincide con el +8,7 KB del CSV: límite del arnés). |
| E5 | Suite completa con `freezegun` en 2026-12-20, 21 y 22 a las 10:00, y en 2026-12-21 a las 00:20 | Mismo resultado en las 4 fechas: 4 fallan, 26 pasan, 4 se saltan. El 2026-12-21 (lunes) "ayer" es domingo: `_reserva` le asigna bloques del lunes y crea una reserva imposible (C-14). |
| E6 | Bordes del código: `GET` del check-out 1 s antes y en el término exacto; edición a los 9 min, a los 10:00 y a los 10:01 | `404` 1 s antes y `200` en el término exacto. La edición a los 9 min da `302`. El `GET` de edición a los 10:00 exactos da `200`. A los 10:01 da `403`: editar no reinició el plazo. El código cumple; los tests no cubren estos bordes. |
| E7 | Tiempo de CPU del primer envío, el segundo y el tercero en el mismo proceso, en `d7a12ff` y `d9c19fc` | `d7a12ff`: 0,010 s en frío y 0,0064 en caliente, 6 plugins de PIL. `d9c19fc`: de 0,027 a 0,029 s en frío y 0,0083 en caliente, 43 plugins. La causa es `validate_image_file_extension` de `ImageField`, que llama a `Image.init()`. |
| E8 | Memoria retenida al cargar el middleware de un `ClientHandler` en `725d165`, `9d2b77c` y `d9c19fc` | 7,3 KB sin whitenoise y 11,8 KB con whitenoise (desde `9d2b77c`): +4,5 KB por cliente cuya primera petición cae en Ejecución. |
| E9 | Reglas de AC3 que la suite no prueba | Sin `foto_final`: `200`, no registra. Observaciones finales de 5 caracteres: `200`, no registra. JPEG y WebP: `302`, registra. "No" con observación y foto: `302`. `foto_integridad`: `302` como anónimo y como solicitante, `200` como personal de apoyo. |
| E10 | Oráculo de AC6-002 contra un registro alterado: tras `asistencia=si`, forzar `asistio=False` | El oráculo `not inasistencias.exists()` sigue en verdadero: no distingue asistencia de ausencia mientras exista D-1. |
| P1 | Suite US-15 ejecutada 3 veces en la copia de `d9c19fc` (SQLite en memoria) | Las 3 veces: 4 fallan (AC6-001, AC6-003, AC6-004, AC7-002), 26 pasan y 4 se saltan, en 9 a 11 s. Coincide con la última columna del informe. El CSV de la copia quedó con 34 filas y 19 columnas (C-12). |

Hipótesis heredadas del informe de US-01, verificadas con datos de US-15:

| Hipótesis de US-01 | En US-15 | Evidencia propia |
| --- | --- | --- |
| C-1 Tolerancia de memoria más estrecha que el ruido | Confirmada | La tolerancia va de 0,81 a 2,15 KB, y el ruido M4 tiene p90 de 5,12 KB. Las 13 bajas son solo de memoria (M1). |
| C-2 Conteos sin tolerancia y `min_especial` | Mecanismo presente, sin efecto en `d9c19fc` | `consultas_db` está en 100 en los 26 tests que pasan. `min_especial` actúa en memoria (AC1-003, AC1-004, AC1-005, AC4-004). Ver C-3. |
| C-3 `SAVEPOINT`/`RELEASE` de US-08 en `2aa7fc9` | **Refutada** | Sin salto de `consultas_db` en `2aa7fc9` en ningún test (M2), y ninguna Ejecución guarda un `Usuario`. El `SAVEPOINT` que sí aparece es de US-15 (`72ac1e6`, E3). Ver C-4. |
| C-4 Páginas de otras historias en Ejecución | Confirmada, con otras historias | Panel de US-14 (`panel_apoyo`) y `historial_personas` en Ejecución. Primeros PASSED que dependen de US-03 (`da01bef`) y US-12 (`561bba1`). Ver C-6. |
| C-5 Muestras copiadas | Confirmada | 169 filas copiadas en 10 commits (C-7). |
| C-6 Fechas de ejecución | Confirmada, con variante | Fechas mezcladas, y la cabecera del informe da una fecha falsa del último commit (C-8). |
| C-7 Tramos anacrónicos | Confirmada, con otras causas | La carpeta `uso/checkout` no existe hasta `0036d3b`, y `Bloque.fecha` llega en `8d11c4c` (C-9). |
| C-8 `sin_passed` no excluido | Confirmada | Los 4 de AC8 cuentan 0 (C-10). |
| C-9 Etiquetas desactualizadas | Variante | El `.md` no tiene ninguna etiqueta en el campo 8 (C-11). |
| C-10 Riesgo de borrar el historial | Confirmada | Reproducido en la copia (P1, C-12). |
| C-11 Lecturas de verificación en Ejecución | Confirmada | Ayudas `_envio()`, `_codigo()` y `Checkout.objects.get` en Ejecución (C-5). |
| C-12 Duplicadas entre peticiones | Confirmada | Hasta 30 duplicadas en AC2-004 (C-13). |

Límites del método:

- Las reproducciones usan SQLite y la herramienta usa PostgreSQL. `historial_personas` usa `ArraySubquery`, que solo existe en PostgreSQL. Por eso, en SQLite:
  - AC6-003 falla con `OperationalError: near "SELECT"` en lugar de `assert 0 == 1`;
  - `/configuracion/sanciones/` responde `500`.
- D-1 se confirmó en SQLite con la misma subconsulta del total para sancionar (E1b), aplicada sobre `inasistencias()`. La conclusión no depende del motor, porque `inasistencias()` no mira el check-out.
- La memoria no se reproduce con la precisión que usa la herramienta. El arnés E4b no reproduce el valor en frío exacto del runner, que corre cada test en un proceso hijo recién bifurcado. Sí reproduce el estado caliente y las cargas de una sola vez.
- E8 explica el escalón de `9d2b77c` en los tests con varios clientes (AC1-005), pero no explica todos los signos. En AC1-001, AC1-002, AC7-001 y AC7-004 el mismo commit baja unos 42 KB, y en AC5-001 y AC6-002 queda en ≈0. La atribución es parcial y así se informa.

---

## 4. Causas transversales

### C-1. Tolerancia de memoria más estrecha que el ruido (FP)

- **Qué pasa:** `toleranciaRuido` usa para la memoria min(0,1 MB, 2σ), con σ estimada de las diferencias entre commits consecutivos. En US-15 resulta de 0,81 a 2,15 KB.
- **Ruido medido (M4):** sobre código idéntico, la memoria varía 1,02 KB de mediana, 5,12 KB en el p90 y hasta 8,19 KB.
- **Una sola muestra:** la memoria se mide en una sola repetición de cada commit (`QA_MEMORIA`), así que cada valor es una muestra única.
- **Efecto:** diferencias de 1 a 17 KB llevan `memoria_peak_mb` y `memoria_final_mb` a valores de 0 a 81 puntos en 13 tests. Esas diferencias están dentro del ruido o son saltos globales.
  - El caso extremo es AC4-002: Δ +1,0 KB contra una tolerancia de 0,81 KB, menos que la mediana del ruido, y `memoria_final_mb` queda en 0.
- **Saltos globales** (≥ 2 KB, mediana por test):

| Commit | Qué es | Tests con salto | Salto típico | Clasificación |
| --- | --- | --- | --- | --- |
| `e61af05` | identidad visual, `base.html` (PR #49) | 8 | +26,6 KB | X; queda fuera de la mediana actual (C-3) |
| `0190b2b` | auditoría de interfaz: toca `reporte.html` y `base.html` (PR #55) | 16 | +7,2 KB | V/FP: plantilla de US-15 compilada en Ejecución (C-2); en caliente no cambia (E4b) |
| `725d165` | limpieza del repositorio (PR #56) | 18 | −3,1 KB | X |
| `9d2b77c` | producción: whitenoise y `LOGGING` en `settings.py` (PR #57) | 22 | +6,7 KB (de −42 a +14,1) | X, global: middleware por cliente (E8) |
| `fe9d8f1` | primer administrador, cambia `es_administrador` en `uso/checkout/permissions.py` (PR #58) | AC4-002, AC5-001, AC5-002 (+5,1 a +8,2); AC4-004 (−5,1) | signo mixto | X, no reproducido |

- **Qué hacer:**
  - En la herramienta, poner un piso de tolerancia de memoria no menor a 8 KB (o un 2 % relativo).
  - Medir la memoria en todas las repeticiones y tomar la mediana.
  - Restar una línea base con un test de control vacío por commit.
- **Para descartar con certeza** que un salto no es de US-15, filtrar la instantánea de `tracemalloc` por archivo (`Snapshot.filter_traces` sobre `src/uso/checkout/`) y comparar solo esas asignaciones.
- **¿Se descarta con certeza hoy?**
  - Que los saltos sean ruido o globales, sí: aparecen a la vez en 16 a 22 tests, en commits que no cambian la lógica del check-out, y el estado caliente es plano (E4b).
  - Que no haya además un aumento pequeño propio de US-15 escondido en el ruido, no: con una sola muestra y sin filtro por archivo no se puede afirmar.

### C-2. Carga perezosa de una sola vez medida en Ejecución (FP)

- **Qué pasa:** el runner corre cada test en un proceso hijo recién bifurcado (`TEST_POR_PROCESO=1`, `SERVIDOR_FORK=1`). Lo que se carga una sola vez por proceso cae dentro de la Ejecución de cada test:
  - **Plugins de PIL.** Desde `72ac1e6`, `foto_final` es un `ImageField`, y su validador `validate_image_file_extension` llama a `Image.init()`, que carga los 43 plugins (antes, 6). Son +1,26 MB retenidos y +0,017 s en el primer envío (E4, E7).
  - **Compilación de plantillas.** `reporte.html` y `base.html` se compilan en la primera petición del proceso (E4: de 266 a 313 KB retenidos en `django.template`).
  - **Middleware del cliente de pruebas.** El calentamiento del `conftest.py` carga un `ClientHandler` descartable, pero cada `Client` nuevo carga el suyo en su primera petición: +4,5 KB por cliente desde `9d2b77c` (E8).
- **Efecto:**
  - El escalón de `72ac1e6` en memoria (+1,35 a +1,54 MB) y en tiempo (+0,03 a 0,04 s) es sobre todo esta carga. En caliente, el envío solo pasa de 0,692 a 0,800 MB de pico (E4) y de 0,0064 a 0,0083 s (E7).
  - Los saltos de `0190b2b` y `9d2b77c` (C-1) son la misma carga con plantillas y middleware distintos.
  - Contraste: AC2-005, que ya validaba una foto de integridad antes de `72ac1e6`, solo sube +250 KB en ese commit.
- **Qué hacer:** que el `conftest.py` precargue en la fixture de sesión lo que se carga una sola vez:
  - `PIL.Image.init()`;
  - una petición de calentamiento por cada cliente creado en el Setup;
  - un `get_template` de las plantillas de la historia.
  - Alternativa: medir la memoria en una segunda repetición dentro del mismo proceso.
- **¿Se descarta con certeza?** Sí para la causa: E4, E4b, E7 y E8 la reproducen y el estado caliente no cambia. No para la cifra exacta de cada commit en frío (límite del arnés).

### C-3. La mediana absorbe el escalón de `72ac1e6` (falso negativo) y conteos sin tolerancia

- **Qué pasa:** el objetivo de cada métrica es la mediana de los commits con PASSED. Los 11 tests que pasan desde `8d11c4c` tienen 11 commits antes de `72ac1e6` y 13 después, así que la mediana ya quedó sobre el escalón.
- **Escalón real de `72ac1e6`** (M2, E3): +11 o +12 consultas, de ellas +9 escrituras (`INSERT` por pregunta) y el `SAVEPOINT`/`RELEASE` de `guardar_reporte`. Por ejemplo:
  - AC2-004: de 49 a 61;
  - AC3-005: de 27 a 38;
  - AC4-001: de 35 a 46;
  - AC5-001 y AC5-002: de 21 a 33.
- **Análisis truncado:** si el informe hubiera terminado en `69c938b`, AC2-004 habría tenido 41, AC3-005 50, AC4-001 50, y AC5-001 y AC5-002 40, con `consultas_db` en 0. En `d9c19fc` tienen de 80 a 85 con `consultas_db` en 100 sin ningún cambio de código que los afecte. La mediana cruzó el escalón en los últimos commits (`eed76db`, `7770bef`, `d9c19fc`), cuando los commits posteriores a `72ac1e6` pasaron a ser mayoría: en `d9c19fc` hay 11 antes y 13 después.
- **Conteos sin tolerancia:** los conteos tienen tolerancia 0 (protocolo 7.2). Hoy no penalizan a nadie, pero +1 consulta en el próximo commit dejaría la métrica en 0 o cerca.
- **Efecto:** el aumento de costo más grande de la historia no se ve en la salud. Es esperado (V: guardar las respuestas tal como se respondieron, AC4-004), pero su forma tiene un costo evitable (R-1).
- **Qué hacer:**
  - En la herramienta, señalar los escalones aunque la mediana los haya absorbido, por ejemplo con una alerta de cambio de nivel por commit.
  - Dar a los conteos una tolerancia mínima de 1 consulta o del 5 %.
  - En la auditoría, revisar siempre la serie (M2), no solo la salud.
- **¿Se descarta con certeza?** Sí: el escalón se ubica en un commit (M2) y se reproduce (E3).

### C-4. `SAVEPOINT`/`RELEASE` de US-08: hipótesis heredada refutada; los de US-15 sí cuentan (X/V)

- **Qué pasa en US-01:** desde `2aa7fc9` (US-08, PR #51) cada `Usuario.save()` agrega `SAVEPOINT` y `RELEASE`.
- **En US-15:** ninguna Ejecución guarda un `Usuario` (las sesiones se abren en el Setup), y M2 no muestra ningún salto en `2aa7fc9`.
- **Lo que sí aparece:** `guardar_reporte` está decorada con `@transaction.atomic` y la vista ya abre otra transacción, así que cada envío agrega su propio `SAVEPOINT`/`RELEASE` (+2, E3). `consultas_db` los cuenta y `consultas_lectura` y `consultas_escritura` no.
- **Efecto:** ninguno en la salud actual (C-3). Si se aplica la recomendación del informe de US-01 de no contar estas sentencias, los conteos de US-15 bajan en 2 por envío desde `72ac1e6`.
- **Qué hacer:** la misma recomendación de US-01 en `conftest.py`. Además, en el código, quitar la transacción anidada (R-1).
- **¿Se descarta con certeza?** Sí.

### C-5. Ayudas, preparación y lecturas de verificación dentro de Ejecución (FP menor, constante)

- **Qué pasa:**
  - **`_envio()`** llama dos veces a `FormularioCheckout.cargar()` (1 `SELECT`). En su primer uso dentro del test, además inserta la fila del listado (`get_or_create`). Los tests cuyo primer `_envio()` cae en Ejecución tienen por eso 1 escritura de preparación. Son AC1-003, AC1-005, AC2-001, AC2-005, AC3-001, AC3-002, AC3-003, AC3-005, AC4-001, AC4-002, AC5-001, AC5-002, AC6-002 y AC7-003.
    - Contraste: AC2-002 y AC2-003, que arman `_envio()` en el Setup, tienen 0 escrituras.
    - AC2-004 tiene 10 porque su primer `_envio()` está en el Setup. Un envío real escribe 10 filas, no 11.
  - **`_codigo()`** hace 1 `SELECT` por llamada, en Ejecución en AC1-005 (6 veces), AC2-001, AC2-002, AC2-003, AC2-005, AC6-001 a AC6-004, AC7-003 y otros.
  - **`Checkout.objects.get(...)`** se lee en Ejecución en AC2-004, AC3-001, AC4-001, AC4-003 (tres veces), AC4-004, AC5-001 y AC5-002.
  - **Preparación en Ejecución:** el envío de AC3-005 y el cambio del listado de AC4-004.
- **Efecto:** cada lectura o escritura suma una consulta que no es del código bajo prueba. Es constante en el historial y no crea saltos, pero infla los valores absolutos y las duplicadas.
- **Qué hacer:** armar los datos del envío y los códigos en el Setup, y leer el estado en Verificación. Si un valor intermedio se necesita, dejarlo anotado en las Notas del caso.
- **¿Se descarta con certeza?** Sí: E3 separa la consulta de la ayuda.

### C-6. Código de otras historias medido y cobertura duplicada con US-14 (X)

- **Qué pasa:**
  - El panel del personal de apoyo (`panel_apoyo`, `uso/views.py` y `uso/services.py`) es código de US-14. Se mide en Ejecución en:
    - AC4-001 y AC7-001 a AC7-004;
    - AC2-001 y AC6-001, por el `follow=True` que sigue la redirección al panel.
  - AC6-003 mide `uso.historial_personas()`, el servicio de la vista de personas del administrador.
  - Los primeros PASSED dependen de otras historias:
    - AC1-004 y AC7-004, del estado "no confirmada" de US-03 (`da01bef`, PR #44);
    - AC6-002, de `inasistencias()` de US-12 (`561bba1`, PR #53);
    - los 34, de `Bloque.fecha` (`8d11c4c`, PR #43).
- **Cobertura duplicada:**
  - US-14 AC6-002, AC6-003 y AC6-004 prueban las mismas marcas del panel que AC7-001, AC7-003 y AC7-004.
  - US-14 AC5-001 y AC5-002 se superponen con AC1-003.
- **Efecto:** hoy el panel es estable en la ventana de estos tests y no baja la salud. Un cambio de US-14 bajaría la salud de US-15.
- **Qué hacer:** quitar el `follow=True` de AC2-001 y AC6-001 (leer el aviso en Verificación con un `GET` aparte o desde la sesión). Mover los `GET` del panel a Verificación cuando no sean la acción observada. Documentar en las Notas de AC7 la superposición con US-14.
- **¿Se descarta con certeza?** Sí, una vez movidos los `GET`.

### C-7. Muestras copiadas (FP)

- **Qué pasa:** en los commits sin cambios relevantes, el runner ejecuta menos repeticiones y copia una fila del commit anterior (`mensaje_error` "Muestra copiada de …").
  - Hay 169 filas copiadas en `48375c8`, `b906a21`, `e61af05`, `be6edc7`, `0190b2b`, `725d165`, `50acfac`, `e6f50ac`, `287be7d` y `eed76db`.
- **Efecto:** como la memoria se mide en una sola repetición, la mediana de esos commits promedia el valor real con el copiado. Eso suaviza la serie y baja la σ, lo que estrecha aún más la tolerancia de C-1.
  - Es llamativo que `e61af05`, `0190b2b` y `725d165` tienen filas copiadas y a la vez saltos de memoria. El salto se ve igual en la fila real, así que la copia no lo crea.
- **Qué hacer:** excluir las filas copiadas del cálculo de σ y de la mediana de memoria.
- **¿Se descarta con certeza?** Sí: las filas se identifican por el mensaje.

### C-8. Fechas mezcladas y fecha falsa del último commit (FP de trazabilidad)

- **Qué pasa:**
  - En el tramo ERROR (`e940d8f` … `2865189`), la columna de fecha tiene la fecha del commit.
  - Desde `0036d3b`, tiene la fecha de ejecución del runner (2026-12-19).
  - La cabecera del informe dice "Fecha del último commit 2026-12-19 01:08:03", pero `d9c19fc` es del 2026-12-15 17:05:41 (`git log`).
- **Efecto:** no afecta la salud, pero cualquier razonamiento temporal hecho sobre el informe es falso (protocolo 7.2).
- **Qué hacer:** que la herramienta use siempre `git log -1 --format=%ci <commit>` para la fecha del commit, y que muestre aparte la fecha de ejecución.

### C-9. Tramos anacrónicos y ventanas distintas (FP)

| Tramo | Resultado | Causa |
| --- | --- | --- |
| `e940d8f` … `2865189` (37 commits) | ERROR en los 34 | `ImportError: No module named 'oev.settings'` o error de colección: `src/uso/checkout` no existe hasta `0036d3b`. Es anacronismo, no la base de datos del aislador. |
| `0036d3b` ("Primer borrador", commit directo en `main`) | FAILED en los 34 | `FieldError: Cannot resolve keyword 'fecha'`: `_reserva` usa `Bloque.fecha`, que llega en `8d11c4c` |
| `8d11c4c` … `d7a12ff` | FAILED en los 12 tests que necesitan el formulario de `72ac1e6`; AC1-004 y AC7-004 solo en `8d11c4c`; AC6-002 hasta `be6edc7` | Formulario, rutas o campos que aún no existían (mensaje de cada test en la sección 6) |
| `72ac1e6` … `d9c19fc` | 26 PASSED, 4 FAILED; los 4 de AC8 en SKIPPED desde `8d11c4c` | Estado actual |

- **Efecto:** la salud usa solo filas PASSED, así que el tramo no baja la salud. Sí deja ventanas de referencia distintas (protocolo 7.2):
  - 24 commits (desde `8d11c4c`, 11 tests);
  - 23 (desde `da01bef`, AC1-004 y AC7-004);
  - 15 (desde `561bba1`, AC6-002);
  - 13 (desde `72ac1e6`, 12 tests).
- **Consecuencia:** las ventanas de 13 commits empiezan sobre el escalón de `72ac1e6`, y las de 24 lo absorben por mayoría (C-3).
- **Qué hacer:** nada en la prueba; leer el "primer PASSED" como inicio de la ventana.

### C-10. La herramienta ya no excluye los tests sin PASSED (FP de la salud global)

- **Qué pasa:** el commit `c7d06e8` de `qa-metricas` (2026-12-18) quitó la exclusión de `sin_passed`. Desde entonces, un test sin ninguna repetición PASSED entra a la salud global con 0. El último commit, `c713343`, no cambia el motor.
- **Contradice el protocolo:** 4.2, 6.4 y 7.3. Los no implementados quedan `sin_passed` y fuera de la global; solo los defectos reales pasan a `!sin_passed` y cuentan con 0.
- **Efecto:** los 4 de AC8 bajan la global de 79,6 a 70,2 (sección 7).
- **Qué hacer:** que el equipo restaure la exclusión en la herramienta o actualice el protocolo. Mientras tanto, informar siempre las dos cifras.

### C-11. Etiquetas ausentes y documentos desactualizados (documental)

- **Etiquetas:** el `.md` de US-15 no tiene ninguna etiqueta en el campo 8.
  - Según 5.5, AC8-001 a AC8-004 deberían tener `sin_passed`.
  - Según 7.3, AC6-001, AC6-003, AC6-004 y AC7-002 deberían tener `!sin_passed`.
  - Con la herramienta actual (C-10) ninguna de las dos cambia el cálculo, pero el `.md` no dice lo que el QA concluye.
- **ADR-15-03:** su tabla de casos afectados todavía dice que AC4-003 está "(marcado `decision_pendiente`)". La marca se quitó en `5027214` y el caso ya aplica la opción 2.
- **ADR-G-12** (concurrencia simulada en secuencia) no lista US-15 AC4-002, aunque ese caso pide "dos veces a la vez" y lo simula en secuencia.
- **ADR-G-05** dice "US-15 AC6-001 a AC6-004 (hoy fallan)", pero AC6-002 pasa: es el posible FP de E10.
- **`docs/uso.md`** (línea 990) dice "Registrar inasistencia no aplica sanciones automáticas en este flujo". Eso describe el comportamiento de D-1 como si fuera intencional, y contradice AC6 y la opción aceptada de ADR-G-05.
- **Qué hacer:** en la próxima auditoría, poner las etiquetas según 5.5 y 7.3 cuando se resuelva C-10, y corregir esas líneas de los ADR y del manual.

### C-12. Riesgo de borrar el historial al correr pytest (operativo)

- **Qué pasa:** `pytest_sessionfinish` de `src/conftest.py` conserva las filas previas solo si `lector.fieldnames == campos` (19 columnas). El CSV tiene 20 (`qa_observacion`). Cualquier `pytest -m us15` manual reemplaza `1-us-15.csv` por las filas nuevas.
- **Confirmado:** en la copia de trabajo, tras P1, el CSV quedó con 34 filas y 19 columnas.
- **Qué hacer:**
  - no ejecutar pytest en el repositorio sin respaldo (protocolo 6.3);
  - pedir que `conftest.py` conserve el historial si sus 19 columnas son un subconjunto de las del archivo, o que la herramienta guarde sus columnas en otro archivo.
- En este análisis no se ejecutó pytest en el repositorio. Los 28 archivos `docs/tests/*.csv` y `*.md` se verificaron con `sha256sum -c` al final.

### C-13. Duplicadas contadas entre peticiones (FP conocido)

- **Qué pasa:** `consultas_duplicadas` cuenta como duplicada la misma sentencia hecha en peticiones distintas del mismo test. Valores en `d9c19fc`:
  - AC2-004, 30; AC4-003, 22; AC2-005, 19; AC3-002, 18; AC3-001, 16;
  - AC4-002, 15; AC1-005, 14; AC4-001, 13.
  - Son sobre todo sesión, usuario, grupos y `buscar` repetidos entre peticiones.
- **Efecto:** la métrica es absoluta y no baja la salud, pero el número no sirve para detectar duplicados reales (protocolo 7.2).
- **La duplicación real de R-1 se ve limpia en E3b**, con una sola petición: `uso_checkout` se lee 3 veces y `buscar` corre 2.

### C-14. Dependencia de la fecha del sistema (FP potencial)

- **Qué pasa:** `_reserva` crea por defecto una reserva de ayer y le asigna los bloques del día de la semana de esa fecha. Si ese día es sábado o domingo, usa los del lunes (`dia = weekday if < 5 else 0`).
  - Cuando el runner corre un domingo o un lunes, "ayer" es fin de semana: la reserva es imposible en el sistema real (protocolo 4.3).
  - Además, `bulk_create` y `update` saltan las reglas del modelo.
- **Efecto hoy:** ninguno. E5 dio el mismo resultado en 4 fechas, incluido el lunes 2026-12-21 a las 00:20. El dato imposible no cambia el resultado, pero un cambio en `buscar` o en el panel que filtre por día hábil haría fallar los tests solo en domingo y en lunes.
- **Qué hacer:** fijar el reloj de la suite con `freezegun` en un día hábil conocido, o usar "el último día hábil" en `_reserva`.
- **¿Se descarta con certeza?** Sí, con el reloj fijado.

---

## 5. Defectos reales y observación real menor

### D-1. La ausencia marcada en el check-out no cuenta como inasistencia (Alta). Casos AC6-001, AC6-003 y AC6-004

- **Síntoma en el CSV:**
  - AC6-001 falla desde `72ac1e6` con `assert [] == [<Solicitud: … Confirmada)>]`.
  - AC6-003 falla desde `561bba1` con `assert 0 == 1`.
  - AC6-004 falla desde `72ac1e6` con `assert 0 == 1`.
  - Antes, fallaban por rutas o campos que aún no existían (sección 6).
- **Causa en `main`:**
  - `Solicitud.objects.inasistencias()` (`src/solicitudes/models.py`) solo cuenta las reservas aceptadas que quedaron no confirmadas o pendientes con fecha ya pasada, y las canceladas desde el lunes de su semana. Su docstring lo dice: "el check-out no anota ausencias".
  - `estado_clave` sigue devolviendo "confirmada" aunque haya un check-out con `asistio=False`.
  - La subconsulta del total para sancionar de `historial_personas` y el detalle de `detalle_de` se apoyan en el mismo criterio.
  - La vista `checkout` (`src/uso/checkout/views.py`) sí guarda `Checkout.asistio=False` con el aviso "Inasistencia registrada…", pero ese dato no se lee en ningún otro lado.
- **Confirmación (7.4), E1:**
  - el registro queda con `asistio=False`;
  - `inasistencias()` vacío, total para sancionar 0, detalle sin eventos e historial del solicitante "Confirmada";
  - con 2 bloques ausentes, 0 inasistencias;
  - el control (una reserva no confirmada) sí se cuenta.
- **Decisión vigente:** ADR-G-05, opción 1 aceptada. Cuentan la ausencia del check-out, no confirmar a tiempo y cancelar en la misma semana, y una reserva de varios bloques es una sola inasistencia. El ADR registra que estos casos fallan hoy.
- **Por qué es Alta (9.1):** el criterio AC6 no se cumple en su flujo principal. Una ausencia comprobada en la sala no llega a las sanciones de US-10/US-12. No es Crítica porque el dato no se pierde: `Checkout.asistio` queda guardado y se puede contar cuando se corrija.
- **Qué hacer:**
  - Reportar al desarrollador: `inasistencias()` debe incluir las reservas con algún check-out `asistio=False`, contadas una vez por reserva, y `estado_clave` debe reflejarlo.
  - Corregir la frase de `docs/uso.md` (C-11).

### D-2. El administrador no ve los bloques sin check-out señalados como pendientes (Alta, a confirmar). Caso AC7-002

- **Síntoma:** falla desde `72ac1e6` con `assert ('Rosa Pérez' in …`. Antes, falla con `NoReverseMatch: historial_checkout`, porque la ruta llega en `72ac1e6`.
- **Causa:**
  - El panel `/apoyo/` exige `es_apoyo` (`user_passes_test` en `src/uso/views.py`) y redirige al administrador a `/apoyo/entrar/`.
  - `historial_checkout` solo lista los check-outs registrados.
  - No existe otra vista del administrador con los bloques terminados pendientes. El manual (`docs/uso.md`) tampoco la describe.
- **Confirmación (7.4), E2:**
  - redirección del panel;
  - historial sin Rosa;
  - 42 vistas HTML del administrador recorridas: solo la de usuarios muestra a Rosa, sin marca de pendiente.
- **Prioridad:** el protocolo 9.1 pone en Alta "falta una funcionalidad que el criterio exige", y AC7 dice "para el personal técnico **y el administrador**". Se consideró Media ("funcionalidad faltante que depende de otra"), porque la vista natural es el panel de US-14.
  - Se propone Alta (supuesto S-3), a confirmar con el responsable como pide el protocolo.
- **Matiz:** basta con dejar entrar al administrador al panel o con agregar una columna de pendientes en una vista suya. El oráculo actual del test es débil y pasaría con casi cualquiera de las dos (ver el caso AC7-002).

### R-1. El envío del check-out escribe una fila por pregunta, anida una transacción y repite lecturas (Baja)

- **Causa:**
  - `guardar_reporte` (`src/uso/checkout/services.py`) hace un `RespuestaCheckout.objects.create` por cada pregunta del listado: 9 `INSERT` con el listado inicial. Como el administrador puede agregar secciones y preguntas, el costo crece con el listado.
  - Además, la función está decorada con `@transaction.atomic` dentro de la transacción de la vista, lo que agrega `SAVEPOINT` y `RELEASE`.
  - La vista lee `Checkout` al inicio y lo vuelve a comprobar dentro del bloque atómico, y llama a `buscar` dos veces.
- **Evidencia:**
  - E3: de 19 a 31 sentencias por envío desde `72ac1e6`.
  - E3b: 3 lecturas de `uso_checkout` y 2 de `buscar`.
  - M2: +9 escrituras en `72ac1e6` en los 6 tests con historia previa que envían el formulario completo: AC2-004, AC3-005, AC4-001, AC5-001, AC5-002 y AC6-002.
- **Efecto en la salud:** ninguno, porque la mediana lo absorbió (C-3). Es código de US-15 y el costo es real.
- **Qué hacer:** reportar la sugerencia al desarrollador:
  - usar `bulk_create` para las respuestas;
  - quitar el `@transaction.atomic` interno o usar `durable=False` sabiendo que ya hay transacción;
  - reutilizar el `registro` leído al inicio cuando la segunda lectura no sea por concurrencia.
  - La segunda lectura dentro del bloque con `select_for_update` sí protege de envíos simultáneos y debe quedarse.

---

## 6. Análisis test por test

### AC1: Checklist por bloque finalizado

#### Caso AC1-001 · Checklist disponible al terminar el bloque

- **Salud:** 100.
- **Resultado:** PASSED en 13 commits desde `72ac1e6`. Antes: `0036d3b` con C-9, y de `8d11c4c` a `d7a12ff` con `assert None is not None`, porque el formulario `asistencia-form` llega en `72ac1e6`.
- **Veredicto:** Sano.
- **Por qué:**
  - La Ejecución es un único `GET` con 7 lecturas, sin escrituras ni duplicadas.
  - La memoria (0,598 MB de pico) es estable en una ventana que empieza después del escalón de `72ac1e6`. En `9d2b77c` baja unos 42 KB, que E8 no explica (atribución parcial), y una bajada no penaliza.
  - Los oráculos son literales: título "Check-out · …" que termina en "08:10–09:40", ficha con "Rosa Pérez" y presencia del formulario de asistencia.
- **Observaciones de la prueba:**
  - El test abre un bloque de ayer: no comprueba "en cuanto termina". E6 muestra que el código responde `404` 1 s antes del término y `200` en el término exacto, pero ningún test lo fija.
  - Solo usa una reserva confirmada (supuesto S-4).
- **Qué hacer:** agregar al caso una variante con el reloj fijado en el término exacto del bloque y 1 s antes (E6).
- **¿Se descarta con certeza?** Sí, para el resultado y la salud.

#### Caso AC1-002 · Ítems exigidos en el checklist

- **Salud:** 100. Bajo 100: `memoria_final_mb` 97 (Δ +1,5 KB contra una tolerancia de 1,34 KB; el promedio de 99,7 redondea a 100).
- **Resultado:** PASSED en 13 commits desde `72ac1e6`. Antes falla porque las preguntas no coincidían con el listado de entonces.
- **Veredicto:** Sano.
- **Por qué:**
  - Compara el texto literal de las 9 preguntas del listado inicial y las opciones "Sí" y "No" de cada una con el criterio.
  - 23 consultas, 8 duplicadas, porque hace dos peticiones: el `GET` y el paso de asistencia.
  - En `memoria_final_mb` la serie baja −43,5 KB en `9d2b77c` y la mediana queda en ese nivel. El +1,5 KB del último valor se acumula en `7770bef` y `d9c19fc`, dentro del ruido.
- **Observaciones de la prueba:**
  - El `POST` con `accion=asistencia` en Ejecución es el paso que muestra el listado, así que es parte de la acción, no preparación.
  - El test depende del listado inicial de `listado_inicial`: si el administrador lo cambia en producción, el criterio lo permite y el test sigue siendo válido porque corre sobre una base nueva.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?** Sí.

#### Caso AC1-003 · Bloque aún no terminado

- **Salud:** 81. Bajo 100: `memoria_peak_mb` 0, `memoria_final_mb` 9.
- **Resultado:** PASSED en 24 commits desde `8d11c4c` (antes, C-9).
- **Veredicto:** Resultado real, salud FP (C-1, C-2).
- **Por qué:**
  - Todo el Δ (+5,1 KB en pico y en final) está en `9d2b77c`. Con un solo cliente cuya primera petición cae en Ejecución, coincide con los +4,5 KB del middleware de whitenoise (E8).
  - La tolerancia es de 1,07 KB, y `memoria_final_mb` usa `min_especial` como objetivo.
  - 15 consultas: 12 lecturas y 1 escritura, que es la fila del listado que inserta `_envio()` en Ejecución (C-5).
- **Observaciones de la prueba:**
  - Usa una reserva en `fecha_base()`, la primera fecha pedible, que está días adelante. No prueba el caso más fino: hoy, antes de la hora de término.
  - E6 confirma que el código rechaza 1 s antes del término.
  - Cubre también el `POST` directo.
- **Qué hacer:**
  - C-1 y C-2.
  - Armar `_envio()` en el Setup.
  - Agregar una variante con el bloque de hoy y el reloj fijado antes del término.
- **¿Se descarta con certeza?** Sí: el Δ completo está en un commit global y E8 lo reproduce dentro del ruido de 1 KB.

#### Caso AC1-004 · Bloque que no corresponde revisar

- **Salud:** 86. Bajo 100: `memoria_peak_mb` 27, `memoria_final_mb` 31.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
  - `0036d3b` falla por C-9.
  - `8d11c4c` falla con `assert [404, 200, 404, 404, 404] == [404, 404, 404, 404, 404]`: la reserva no confirmada abría el check-out hasta que US-03 (`da01bef`, PR #44) introdujo ese estado (C-6).
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:**
  - Δ +5,6 KB en pico y +4,6 en final, casi todo en `9d2b77c` (+5,4 y +4,4).
  - El objetivo es `min_especial`, fijado tras la bajada de −2,6 KB de `2aa7fc9`, ajena a la historia.
  - 26 consultas, todas lecturas, con 8 duplicadas por los 5 `GET`.
- **Observaciones de la prueba:**
  - `"X-01"` no tiene el formato de un código. El `404` puede venir del resolvedor de URL o de la vista. `"T-999999"` sí ejercita la búsqueda de la vista.
  - Las tres reservas usan bloques distintos (08:10, 09:40, 11:10) del mismo día, como corresponde.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí para el escalón de `9d2b77c`. El objetivo en el mínimo histórico es el mecanismo de C-3.

#### Caso AC1-005 · Check-out restringido al personal de apoyo

- **Salud:** 80. Bajo 100: `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-2).
- **Por qué:**
  - El escalón de `9d2b77c` es de +14,1 KB en pico y en final. Son 3 clientes nuevos (anónimo, solicitante y validador) que cargan su middleware en Ejecución: 3 × 4,5 KB = 13,5 KB (E8).
  - El Δ total es de +16,4 y +17,4 KB, con tolerancia de 1,07 KB y objetivo en `min_especial`.
  - 27 consultas y 14 duplicadas, por 6 peticiones.
- **Observaciones de la prueba:**
  - Llama a `_codigo()` 6 veces y a `_envio()` 3 veces dentro de Ejecución (C-5).
  - El oráculo fija la redirección a `/apoyo/entrar/` también para usuarios con sesión y otro rol. Coincide con el `user_passes_test` de la vista, pero el criterio solo dice "impedir".
  - No incluye al administrador, que el criterio no menciona.
- **Qué hacer:**
  - C-2: una petición de calentamiento por cliente en el Setup.
  - Mover `_codigo()` y `_envio()` al Setup.
- **¿Se descarta con certeza?** Sí: E8 reproduce 13,5 de los 14,1 KB.

### AC2: Ítems obligatorios marcados

#### Caso AC2-001 · Envío con todos los ítems respondidos

- **Salud:** 100.
- **Resultado:** PASSED en 13 commits desde `72ac1e6`. De `8d11c4c` a `d7a12ff` falla con `'Checkout' object has no attribute 'asistio'`.
- **Veredicto:** Sano.
- **Por qué:**
  - 40 consultas, de ellas 11 escrituras: 1 del listado por `_envio()`, 1 del check-out y 9 respuestas, que es el patrón de R-1.
  - Su ventana empieza sobre el escalón de `72ac1e6`, así que no lo ve.
  - El oráculo exige el aviso de registro, `asistio` verdadero y las mismas preguntas que el listado.
- **Observaciones de la prueba:**
  - `follow=True` mide en Ejecución el panel de US-14 tras la redirección (C-6).
  - Verifica las claves de `registro.respuestas`, no sus valores ("si").
- **Qué hacer:**
  - Quitar `follow=True` y leer el aviso en Verificación.
  - Comprobar también los valores de las respuestas.
- **¿Se descarta con certeza?** Sí.

#### Caso AC2-002 · Envío con ítems obligatorios sin marcar

- **Salud:** 82. Bajo 100: `memoria_peak_mb` 10, `memoria_final_mb` 10.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-1, C-2).
- **Por qué:**
  - Δ +9,5 KB en las dos métricas, compuesto por:
    - `0190b2b` +7,2 (recompila `reporte.html` al mostrar el formulario rechazado);
    - `725d165` −3,6;
    - `9d2b77c` +8,7 en pico y +7,7 en final.
  - La tolerancia es de 2,15 KB.
  - E4b muestra este mismo envío plano en caliente en los cuatro commits (pico de 0,798 a 0,801 MB).
  - 15 consultas y 0 escrituras, porque arma `_envio()` en el Setup. Junto con AC2-003, es de los pocos tests que envían sin la escritura de preparación de C-5.
- **Observaciones de la prueba:** quita un solo ítem (`respuesta_basura`). El criterio dice "cualquier ítem", y uno es representativo, pero no prueba el primero ni el último ni la omisión de todos.
- **Qué hacer:**
  - C-1 y C-2.
  - Parametrizar sobre los 9 ítems, o al menos agregar la omisión de todos.
- **¿Se descarta con certeza?** No del todo: el estado caliente es plano (E4b), pero el valor en frío de `9d2b77c` no se reprodujo (E4b da −44 KB y el CSV +8,7).

#### Caso AC2-003 · Asistencia sin indicar

- **Salud:** 100.
- **Resultado:** PASSED en 13 commits desde `72ac1e6`. De `8d11c4c` a `d7a12ff` falla con `302 == 200`: sin el campo de asistencia el formulario se aceptaba.
- **Veredicto:** Sano.
- **Por qué:**
  - Una sola petición con 7 lecturas y sin escrituras.
  - El rechazo no llega a la transacción, porque `AsistenciaForm` falla antes.
  - El oráculo exige `200`, el error en el grupo de asistencia y que no haya registro.
- **Observaciones de la prueba:** comprueba que hay una lista de errores en el grupo de asistencia, pero no su texto.
- **Qué hacer:** afirmar el literal del mensaje de error.
- **¿Se descarta con certeza?** Sí.

#### Caso AC2-004 · Respuestas manipuladas

- **Salud:** 80. Bajo 100: `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-1, C-3).
- **Por qué:**
  - Δ +10,0 KB en pico y +9,7 en final, de `9d2b77c` (+9,7 y +8,2) y `0190b2b` (+4,1).
  - En `72ac1e6` pasó de 49 a 61 consultas y de 1 a 10 escrituras. Con el informe truncado en `69c938b` su salud sería 41 con `consultas_db` en 0 (C-3).
  - Con 30 es el test con más duplicadas de la historia (C-13): hace tres envíos.
- **Observaciones de la prueba:**
  - Junta tres variantes en una Ejecución: valor inválido, revisión anterior del listado y pregunta inventada.
  - El tercer envío, que se acepta, no tiene comprobado su código de estado.
  - Lee `Checkout.objects.get` en Ejecución (C-5).
  - El envío desactualizado se arma en el Setup antes de subir la revisión, lo que es correcto.
- **Qué hacer:**
  - Comprobar el estado del tercer envío.
  - Separar las tres variantes o anotar en el caso que el tercer envío registra.
  - C-1 y C-5.
- **¿Se descarta con certeza?** El conteo, sí (V, E3). La memoria, no del todo (mismo límite que AC2-002).

#### Caso AC2-005 · Ítem incumplido sin antecedentes

- **Salud:** 82. Bajo 100: `memoria_peak_mb` 10, `memoria_final_mb` 11.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-1, C-2).
- **Por qué:**
  - Δ +9,0 KB en pico y +7,9 en final, de tres commits:
    - `0190b2b` +6,1 y +4,1;
    - `9d2b77c` +6,7;
    - `7770bef` +2,6 (bloques por área, PR #65; solo este test lo muestra).
  - En `72ac1e6` sube solo +250 KB, frente a +1,3 a 1,5 MB de los demás: ya validaba una foto de integridad antes de ese commit, así que PIL ya estaba cargado (C-2).
  - 37 consultas y 19 duplicadas, por dos envíos.
- **Observaciones de la prueba:**
  - El primer envío deja el "No" sin observación ni foto y espera los dos mensajes.
  - El segundo deja una observación corta, menor a 10 caracteres.
  - No prueba un "No" con observación válida y sin foto, que es la combinación que aísla la regla de la foto.
- **Qué hacer:**
  - C-1 y C-2.
  - Agregar la variante "observación válida, sin foto".
- **¿Se descarta con certeza?** Que la baja sea global, sí; la cifra exacta en frío, no (C-2).

### AC3: Observaciones e imagen de evidencia

#### Caso AC3-001 · Observaciones y fotografía de evidencia

- **Salud:** 100.
- **Resultado:** PASSED en 13 commits desde `72ac1e6`. De `8d11c4c` a `d7a12ff` falla con `(None is not None)`.
- **Veredicto:** Sano.
- **Por qué:**
  - Comprueba el `textarea` de observaciones, el campo de archivo con `accept="image/jpeg,image/png,image/webp"`, el texto guardado y el archivo en disco.
  - 46 consultas, 11 escrituras y 16 duplicadas, estables en su ventana.
- **Observaciones de la prueba:**
  - ADR-15-02 asigna a este caso la regla "la foto final del cierre es obligatoria aunque todo se cumpla", y el test no la prueba.
  - Tampoco prueba el mínimo de las observaciones finales ni la aceptación real de JPEG y WebP. El test solo mira el atributo `accept`, que el navegador puede ignorar.
  - E9 confirma que el código cumple las tres reglas: es un hueco de cobertura, no un falso positivo.
- **Qué hacer:** agregar al caso las variantes de E9:
  - envío sin `foto_final`, que debe rechazarse;
  - observaciones finales cortas, que deben rechazarse;
  - JPEG y WebP, que deben aceptarse.
- **¿Se descarta con certeza?** Sí para lo que prueba. La regla de ADR-15-02 solo está confirmada por E9, no por la suite.

#### Caso AC3-002 · Archivo que no es una imagen válida

- **Salud:** 80. Bajo 100: `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 13 commits desde `72ac1e6`. De `8d11c4c` a `d7a12ff` falla con `REVISAR not in []`.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:**
  - Su ventana de 13 commits tiene 10 después de `9d2b77c`, así que la mediana queda sobre los saltos globales de `0190b2b` (+6,1), `725d165` (−4,1) y `9d2b77c` (+6,1), y ninguno de ellos lo penaliza.
  - El Δ (+3,1 KB en pico y +2,0 en final) aparece recién en los dos últimos commits: unos +2 KB en `7770bef` y +1 KB en `d9c19fc`. Desde `9d2b77c` hasta `eed76db` la serie se mueve como mucho 1 KB.
  - Ese Δ está dentro del p90 del ruido (5,12 KB), con tolerancias de 1,07 y 1,61 KB.
  - 35 consultas y 18 duplicadas, por dos envíos.
- **Observaciones de la prueba:** cubre las dos lecturas del criterio: un texto que se hace pasar por PNG y un GIF real de formato no permitido, con su mensaje literal.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Que sea ruido, casi: el Δ está en los dos últimos commits, que no tocan el check-out, y es menor que el p90 del ruido. Con una sola muestra, no con certeza (C-1).

#### Caso AC3-003 · Imagen que excede el tamaño máximo

- **Salud:** 100.
- **Resultado:** PASSED en 13 commits desde `72ac1e6`. De `8d11c4c` a `d7a12ff` falla con `302 == 200`: el tamaño no se validaba.
- **Veredicto:** Sano.
- **Por qué:**
  - La memoria es la más alta de la historia (13,95 MB de pico), porque la imagen de más de 5 MB con ruido se sube en Ejecución. Es estable y no baja.
  - 20 consultas, con la escritura de C-5.
  - El oráculo exige el mensaje literal y que no haya registro.
- **Observaciones de la prueba:**
  - El tamaño se comprueba con un `assert` en el Setup, lo que es correcto como precondición.
  - No prueba el borde: exactamente 5 MB, aceptado, y 5 MB + 1 byte, rechazado.
- **Qué hacer:** agregar el borde.
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-004 · Acceso restringido a la evidencia

- **Salud:** 100.
- **Resultado:** PASSED en 13 commits desde `72ac1e6`. De `8d11c4c` a `d7a12ff` falla con `NoReverseMatch: foto_cierre`.
- **Veredicto:** Sano.
- **Por qué:**
  - Hace `GET` de la foto final con el cliente de apoyo, que ya hizo peticiones en el Setup, y con 3 clientes nuevos. En `9d2b77c` tiene un escalón de +13,8 KB, que coincide con 3 × 4,5 KB de E8, igual que AC1-005.
  - Ese escalón no le baja la salud porque su ventana de 13 commits tiene 10 después de `9d2b77c`: la mediana ya está sobre él (C-3).
  - 13 lecturas y 1 duplicada.
- **Observaciones de la prueba:**
  - Solo prueba la foto final (`foto_cierre`). Las fotos de integridad de cada "No" (`foto_integridad`) usan la misma regla `puede_consultar`, pero ningún test las cubre.
  - E9 confirma la regla de `foto_integridad`: `302` para anónimo y solicitante, `200` para el personal de apoyo.
- **Qué hacer:** agregar la variante de `foto_integridad`.
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-005 · Robustez ante caracteres especiales o maliciosos

- **Salud:** 85. Bajo 100: `memoria_peak_mb` 24, `memoria_final_mb` 29.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-1, C-3, C-5).
- **Por qué:**
  - Δ +6,4 KB en pico y +5,1 en final, de tres commits:
    - `0190b2b` +5,1 y +3,1;
    - `725d165` −3,6 y −3,1;
    - `9d2b77c` +6,7 y +7,2.
  - En `72ac1e6` sube de 27 a 38 consultas. Truncado en `69c938b`, su salud sería 50 con `consultas_db` en 0 (C-3).
- **Observaciones de la prueba:**
  - La acción observada es la consulta del registro (el `GET`), pero el envío con el `<script>` también está en Ejecución. Es preparación, y es lo que trae las 11 escrituras (C-5).
  - Prueba el contenido de texto, no un atributo. El autoescape de Django es global, así que el riesgo es bajo.
- **Qué hacer:**
  - Mover el envío al Setup.
  - C-1.
- **¿Se descarta con certeza?** El resultado, sí. La memoria, no del todo (C-1).

### AC4: Registro asociado al bloque y no editable

#### Caso AC4-001 · Registro asociado al bloque

- **Salud:** 82. Bajo 100: `memoria_peak_mb` 8, `memoria_final_mb` 9.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-1, C-6).
- **Por qué:**
  - Δ +11,3 KB en pico y +10,8 en final. Es el mayor de la historia en `0190b2b` (+11,3 y +10,2), porque renderiza en Ejecución dos plantillas que ese commit cambió: `reporte.html` completado y el panel de US-14 con `base.html`.
  - A eso se suma `9d2b77c` (+7,2 y +6,1).
  - En `72ac1e6` pasó de 35 a 46 consultas. Truncado en `69c938b`, su salud sería 50 (C-3).
- **Observaciones de la prueba:**
  - `assert segundo != primero` no puede fallar: dos `SolicitudBloque` distintos siempre tienen códigos distintos.
  - La parte útil, que el segundo bloque sigue pendiente, la cubre la fila "Hacer check-out" del panel.
  - El `GET` del panel (US-14) y `Checkout.objects.get()` están en Ejecución (C-5, C-6).
- **Qué hacer:**
  - Reemplazar la aserción vacía por `not Checkout.objects.filter(ticket__ticket=segundo).exists()`.
  - Mover el panel y la lectura a Verificación.
- **¿Se descarta con certeza?** Sí para el escalón de `9d2b77c`. Para `0190b2b`, sí que es carga de plantillas (E4b plano en caliente), no que su cifra exacta lo sea.

#### Caso AC4-002 · Segundo envío para el mismo bloque

- **Salud:** 90. Bajo 100: `memoria_final_mb` 0.
- **Resultado:** PASSED en 13 commits desde `72ac1e6`. De `8d11c4c` a `d7a12ff` falla con `no attribute 'asistio'`.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:**
  - Es el caso más claro de C-1: Δ +1,0 KB contra una tolerancia de 0,81 KB, menos que la mediana del ruido medido (1,02 KB).
  - Los escalones de `725d165` (−4,1), `9d2b77c` (+5,1) y `fe9d8f1` (+6,1) quedan antes de la mediana. Desde `fe9d8f1` la serie es plana, y solo `d9c19fc` sube +1,0 KB.
  - 46 consultas y 15 duplicadas, por tres envíos.
- **Observaciones de la prueba:**
  - "Dos veces a la vez" se simula en secuencia: un reenvío del mismo usuario y otro de un segundo apoyo con `asistencia=no`.
  - ADR-G-12 acepta esa simulación, pero no lista este caso (C-11).
  - El `select_for_update` de la vista no se ejercita con concurrencia real ni en SQLite.
  - El rechazo responde con la misma redirección que un éxito, así que el usuario no sabe que su envío no se guardó. Es relevante para AC8-004.
- **Qué hacer:**
  - C-1.
  - Agregar AC4-002 a la lista de ADR-G-12.
  - Si se quiere certeza sobre la concurrencia, un test con `transaction=True` y dos hilos sobre PostgreSQL, marcado aparte.
- **¿Se descarta con certeza?** La salud, sí (Δ menor que el ruido). Que dos envíos simultáneos no dupliquen, no: por diseño, ADR-G-12 no lo prueba.

#### Caso AC4-003 · Edición de un check-out enviado

- **Salud:** 100.
- **Resultado:** PASSED en 13 commits desde `72ac1e6`. De `8d11c4c` a `d7a12ff` falla con `NoReverseMatch: editar_checkout`.
- **Veredicto:** Posible FP del resultado.
- **Por qué:**
  - Acepta `403` o `404` para la otra persona, que son dos contratos distintos. El código responde `403` (`PermissionDenied`), pero el test pasaría igual si respondiera `404`.
  - El momento tardío se calcula como `registro.limite_edicion + 1 s`, es decir, desde la propia implementación. Si `limite_edicion` sumara 60 minutos en lugar de 10, el test seguiría pasando.
  - E6 confirma por otra vía que hoy el plazo es de 10 minutos y que editar no lo reinicia.
  - 60 consultas y 22 duplicadas, con 3 lecturas de `Checkout` en Ejecución (C-5).
- **Observaciones de la prueba:**
  - No prueba el borde de las 10:00 exactas ni que editar no reinicia el plazo, dos puntos que ADR-15-03 fija.
  - La tabla de ADR-15-03 todavía dice que el caso está en `decision_pendiente` (C-11).
- **Qué hacer:**
  - Fijar un solo código de estado (`403`).
  - Calcular el momento tardío como `registrado_en + timedelta(minutes=10, seconds=1)`, literal del criterio.
  - Agregar la edición a los 9 min seguida de un intento a los 10:01, que debe rechazarse (E6).
- **¿Se descarta con certeza?** No, tal como está. Sí, con los tres cambios.

#### Caso AC4-004 · Conservación del checklist respondido

- **Salud:** 94. Bajo 100: `memoria_peak_mb` 81, `memoria_final_mb` 59.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:**
  - Es el único test que bajó en `72ac1e6`: −1 consulta (de 10 a 9) y −27,6 KB de pico. Desde ese commit, el `GET` de un registro completado deja de llamar a `FormularioCheckout.cargar()`, que solo se llama en un `POST` con asistencia válida (lectura de `git diff` de `views.py`).
  - Esa bajada fija el objetivo del pico en `min_especial`.
  - Después, `0190b2b` (+5,1), `9d2b77c` (+6,1 y +5,1) y `fe9d8f1` (−5,1 y −4,1) dejan un Δ de +5,1 y +3,6 KB.
- **Observaciones de la prueba:**
  - El cambio del listado (`listado.save()`, 1 escritura) está en Ejecución, pero es preparación. La acción observada es el `GET` del registro (C-5).
  - El Teardown no restaura `secciones` ni `revision` del listado. No tiene efecto mientras cada test corra en su transacción, pero deja estado si algún día se ejecuta sin ella.
- **Qué hacer:**
  - Mover la publicación del listado nuevo al Setup.
  - Restaurar el listado en el Teardown.
  - C-1.
- **¿Se descarta con certeza?** Sí para la bajada de `72ac1e6` (código leído) y para los saltos globales. El residuo de +3,6 KB en final está dentro del ruido.

### AC5: Autor y fecha registrados automáticamente

#### Caso AC5-001 · Autor, fecha y hora del envío

- **Salud:** 83. Bajo 100: `memoria_peak_mb` 14, `memoria_final_mb` 14.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-1, C-3).
- **Por qué:**
  - Δ +6,3 KB en pico y +6,4 en final, de `fe9d8f1` (+5,1), `63c714a` (+2,0) y `725d165` (−2,8 y −2,6).
  - A diferencia de AC2-002, no lo afecta `0190b2b`: el envío aceptado redirige sin renderizar `reporte.html`.
  - En `72ac1e6` pasó de 21 a 33 consultas. Truncado en `69c938b`, su salud sería 40 con `consultas_db` en 0 (C-3).
- **Observaciones de la prueba:**
  - `antes` se toma en el Setup y el oráculo exige `antes <= registrado_en <= now()`, que es correcto.
  - Lee el registro en Ejecución (C-5).
- **Qué hacer:** C-1. Mover `Checkout.objects.get` a Verificación.
- **¿Se descarta con certeza?** No para el escalón de `fe9d8f1`, que no se reprodujo. Es X (US-08) y aparece con signo mixto en otros tests (AC4-004 −5,1), lo que apunta a ruido.

#### Caso AC5-002 · Autor y hora no falsificables

- **Salud:** 83. Bajo 100: `memoria_peak_mb` 13, `memoria_final_mb` 14.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:**
  - Tiene las mismas 33 consultas que AC5-001, porque los campos falsificados se ignoran.
  - Su memoria sube más en `fe9d8f1` (+8,2 en pico y +7,2 en final), con Δ total de +6,7 y +6,4 KB.
  - Que dos tests con la misma Ejecución difieran 3 KB en el mismo commit es una medida directa del ruido de C-1.
- **Observaciones de la prueba:** envía `registrado_por` y `registrado_en` falsos. El oráculo exige el usuario de la sesión y la hora del servidor, que es lo que pide el criterio.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Igual que AC5-001: no para `fe9d8f1`, aunque la diferencia con AC5-001 apunta a ruido.

#### Caso AC5-003 · Autor y hora visibles en el registro

- **Salud:** 100.
- **Resultado:** PASSED en 13 commits desde `72ac1e6`. De `8d11c4c` a `d7a12ff` falla con `assert False`: la línea "Lo registró…" no existía.
- **Veredicto:** Sano.
- **Por qué:**
  - Una sola petición de otra cuenta de apoyo, con 7 lecturas, sin duplicadas.
  - El oráculo es literal: "Lo registró apoyo@uach.cl el …" y termina en la hora local de registro.
- **Observaciones de la prueba:**
  - La plantilla muestra el correo y no el nombre ("Pedro Apoyo"). El criterio dice "quién", así que ambos sirven.
  - La fecha del medio ("el j de F") no se comprueba.
- **Qué hacer:** comprobar la línea completa, con la fecha.
- **¿Se descarta con certeza?** Sí.

### AC6: Ausencia registrada como inasistencia

#### Caso AC6-001 · Ausencia registrada como inasistencia

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en los 25 commits ejecutables:
  - `0036d3b`: C-9;
  - `8d11c4c` a `be6edc7`: `no attribute 'inasistencias'`;
  - `561bba1` y `d7a12ff`: el aviso, porque sin el campo de asistencia el envío se rechazaba;
  - `72ac1e6` a `d9c19fc` (13 commits): `assert [] == [<Solicitud: … Confirmada)>]`.
- **Veredicto:** Defecto real (D-1).
- **Por qué:** desde `72ac1e6` el aviso "Inasistencia registrada…" pasa y falla siempre la misma aserción del oráculo. La reserva no aparece en `inasistencias()` aunque el check-out se guardó con `asistio=False` (E1a).
- **Observaciones de la prueba:**
  - `follow=True` mide el panel de US-14 en Ejecución (C-6).
  - El oráculo usa `inasistencias()`, la API del modelo. Para el "historial del solicitante" que nombra el criterio convendría además mirar la página `?vista=anteriores`, que hoy dice "Confirmada" (E1d).
- **Qué hacer:**
  - Reportar D-1.
  - Agregar el oráculo visible del historial.
  - Etiqueta `!sin_passed` cuando se resuelva C-10.
- **¿Se descarta con certeza?** Sí (E1).

#### Caso AC6-002 · Asistencia sin inasistencia

- **Salud:** 100.
- **Resultado:** PASSED en 15 commits desde `561bba1`. De `8d11c4c` a `be6edc7` falla con `no attribute 'inasistencias'`.
- **Veredicto:** Posible FP del resultado.
- **Por qué:**
  - El oráculo `not inasistencias.exists()` no puede fallar mientras exista D-1. `inasistencias()` no mira el check-out, y E10 muestra que sigue verdadero con el registro forzado a `asistio=False`.
  - Ya pasaba en `561bba1` y `d7a12ff`, cuando el check-out ni siquiera tenía el campo de asistencia.
  - Su salud de 100 tampoco informa: en `72ac1e6` habría tenido 40 con una ventana de solo 2 PASSED (análisis truncado). La mediana absorbió el escalón de 20 a 32 consultas (C-3).
- **Observaciones de la prueba:** es el caso de ADR-G-05 que el ADR da por fallido, pero pasa (C-11).
- **Qué hacer:**
  - Agregar en Verificación `registro.asistio is True`, que discrimina hoy.
  - Agregar un control positivo: una reserva gemela con `asistencia=no` que sí debe contarse. Hoy fallaría por D-1, así que queda condicionado a corregir D-1, o se deja solo la primera aserción.
- **¿Se descarta con certeza?** No, sin el cambio. Sí, con `asistio is True`.

#### Caso AC6-003 · Inasistencia considerada para sancionar

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en los 25 commits ejecutables:
  - `8d11c4c` a `be6edc7`: `no attribute 'historial_personas'`;
  - `561bba1` a `d9c19fc` (15 commits): `assert 0 == 1`.
- **Veredicto:** Defecto real (D-1).
- **Por qué:**
  - La misma aserción falla desde `561bba1` por dos causas sucesivas.
  - Hasta `d7a12ff` el `POST {"asistencia": "no"}` se rechazaba y no había registro.
  - Desde `72ac1e6` el registro existe, pero el total para sancionar no lo cuenta (E1b: 0).
- **Observaciones de la prueba:**
  - Llama al servicio interno `uso.historial_personas()`, no a la vista que usa la administración. Ese servicio usa `ArraySubquery`, solo de PostgreSQL: en SQLite el test falla con `OperationalError` y no con la aserción (P1, límites del método).
- **Qué hacer:**
  - Reportar D-1.
  - Verificar el total en la vista de sanciones del administrador, que es lo que el criterio nombra, con el marcador de PostgreSQL que use el proyecto.
  - Etiqueta `!sin_passed`.
- **¿Se descarta con certeza?** Sí (E1b, y `inasistencias()` no mira el check-out, sin importar el motor).

#### Caso AC6-004 · Reserva de varios bloques con ausencia

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en los 25 commits ejecutables:
  - `8d11c4c` a `be6edc7`: `no attribute 'inasistencias'`;
  - `561bba1` y `d7a12ff`: `FieldError: Cannot resolve keyword 'asistio'`;
  - `72ac1e6` a `d9c19fc` (13 commits): `assert 0 == 1`.
- **Veredicto:** Defecto real (D-1).
- **Por qué:** la primera aserción (2 check-outs con `asistio=False`) pasa. Falla la segunda, una sola inasistencia, con 0 (E1e).
- **Observaciones de la prueba:** el oráculo discrimina las dos lecturas de ADR-G-05. Una corrección que cuente por bloque daría 2 y seguiría fallando, como corresponde a la opción 1 aceptada.
- **Qué hacer:** reportar D-1. Etiqueta `!sin_passed`.
- **¿Se descarta con certeza?** Sí.

### AC7: Bloques sin check-out señalados como pendientes

#### Caso AC7-001 · Bloque pendiente para el personal de apoyo

- **Salud:** 100.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Sano.
- **Por qué:**
  - Un `GET` del panel de US-14 con 7 lecturas.
  - El −42 KB de `9d2b77c` es una bajada y no penaliza. En `72ac1e6` solo sube +1,0 KB: el test no envía nada, así que no carga PIL (contraste con C-2).
  - El oráculo exige el enlace "Hacer check-out" en la fila.
- **Observaciones de la prueba:**
  - No comprueba que el enlace apunte al check-out de ese código.
  - Duplica la cobertura de US-14 AC6-002 (C-6).
- **Qué hacer:** comprobar el `href` del enlace (`checkout_apoyo` con el código).
- **¿Se descarta con certeza?** Sí.

#### Caso AC7-002 · Bloque pendiente para el administrador

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en los 25 commits ejecutables:
  - `8d11c4c` a `d7a12ff`: `NoReverseMatch: historial_checkout`;
  - `72ac1e6` a `d9c19fc` (13 commits): `assert ('Rosa Pérez' in …`.
- **Veredicto:** Defecto real (D-2).
- **Por qué:** desde `72ac1e6` falla siempre la misma aserción. Ni el panel (redirige al ingreso) ni el historial (solo registrados) muestran a Rosa. E2 lo confirma en 42 vistas.
- **Observaciones de la prueba:**
  - El oráculo es débil para cuando se corrija:
    - `dia.status_code == 200 or historial.status_code == 200` pasa con cualquiera de las dos;
    - `"Pendiente" in visto` encontraría cualquier "Pendiente" de la página, por ejemplo el estado de una solicitud.
  - Una vez corregido D-2, el test podría pasar por una razón ajena.
- **Qué hacer:**
  - Reportar D-2.
  - Cuando el equipo decida la vista, reescribir el oráculo sobre la fila del bloque de Rosa en esa vista, con su marca literal de pendiente.
  - Etiqueta `!sin_passed`.
- **¿Se descarta con certeza?** Que el defecto existe, sí (E2). Que el test detecte bien la corrección, no, hasta reescribir el oráculo.

#### Caso AC7-003 · Fin del señalamiento al completar

- **Salud:** 100.
- **Resultado:** PASSED en 13 commits desde `72ac1e6`. De `8d11c4c` a `d7a12ff` falla con `NoReverseMatch: historial_checkout`.
- **Veredicto:** Posible FP del resultado (mitad del administrador).
- **Por qué:**
  - Para el personal de apoyo, el oráculo es bueno: la fila pasa de "Hacer check-out" a "Completado".
  - Para el administrador, el criterio pide que el bloque "deja de figurar como pendiente", pero el test solo comprueba que Rosa aparece en el historial de registrados. Como el administrador nunca lo vio pendiente (D-2), esa mitad no prueba el fin de un señalamiento.
  - 44 consultas, 11 escrituras; la ventana empieza sobre `72ac1e6`.
- **Observaciones de la prueba:** el envío está en Ejecución y es parte de la acción (completar). El panel es de US-14 (C-6).
- **Qué hacer:** cuando se corrija D-2, verificar la ausencia de la marca de pendiente en la vista del administrador, antes y después del envío.
- **¿Se descarta con certeza?** La mitad del personal de apoyo, sí. La del administrador, no hasta D-2.

#### Caso AC7-004 · Bloques que no requieren check-out

- **Salud:** 100.
- **Resultado:** PASSED en 23 commits desde `da01bef`. En `8d11c4c` falla con `assert 'Hacer check-out' not in '08:10–09:40...er check-out'`: la no confirmada se señalaba antes de US-03.
- **Veredicto:** Posible FP del resultado.
- **Por qué:**
  - Solo afirma ausencias: "Hacer check-out" no está en la tabla de ayer ni en la de la fecha futura.
  - Pasaría con una tabla vacía o con un panel que dejara de listar esas reservas, porque no comprueba que las tres reservas aparecen con su marca neutra ("—").
  - Su fallo en `8d11c4c` muestra que sí discrimina el caso de la no confirmada.
  - 14 lecturas, estables.
- **Observaciones de la prueba:** usa `fecha_base()` para "aún no terminado", la misma limitación de AC1-003. Duplica US-14 AC6-004 (C-6).
- **Qué hacer:** agregar un control positivo: que las filas 08:10 y 09:40 de ayer y la 08:10 futura existen y muestran "—".
- **¿Se descarta con certeza?** No, sin el control. Sí, con él.

### AC8: Respaldo en el navegador ante cortes de conexión

Los 4 casos están en `skip` ("Pendiente de implementación") desde `8d11c4c`. Antes fallan solo en `0036d3b` (C-9). La funcionalidad no existe. ADR-15-01 fija sus reglas (hasta el fin del día, sin fotos), y ADR-G-13 lo deja como prueba manual hasta que se implemente.

Todos tienen salud 0 por C-10 y su veredicto es **No implementado**. El `skip` está dentro de Ejecución, así que el Setup crea los datos antes de saltar, sin efecto en la salud. Lo que cambia entre ellos son los riesgos de diseño.

#### Caso AC8-001 · Respuestas conservadas ante un corte de conexión

- **Salud:** 0 (sin PASSED; C-10).
- **Resultado:** SKIPPED en 24 commits desde `8d11c4c`; FAILED solo en `0036d3b` (C-9).
- **Veredicto:** No implementado.
- **Por qué:** no hay código de respaldo en el navegador. El `skip` es la única instrucción de la Ejecución.
- **Observaciones de la prueba:** "hasta el fin del día" depende del reloj del navegador. La prueba en el navegador (ADR-G-13) necesitará fijar ese reloj, o el test será sensible a la hora en que corra.
- **Qué hacer:** `sin_passed` hasta implementar. Al implementar, fijar el reloj del navegador.
- **¿Se descarta con certeza?** Sí: no es un defecto, es funcionalidad pendiente.

#### Caso AC8-002 · Envío al recuperar la conexión

- **Salud:** 0 (sin PASSED; C-10).
- **Resultado:** SKIPPED en 24 commits desde `8d11c4c`.
- **Veredicto:** No implementado.
- **Por qué:** sin el respaldo de AC8-001 no hay envío diferido.
- **Observaciones de la prueba:** "registrado una sola vez" ya lo garantiza el servidor (AC4-002). El riesgo es que el envío diferido no lleve las fotos, que ADR-15-01 excluye del navegador, mientras `foto_final` es obligatoria (ADR-15-02, E9). Hoy un envío diferido sin foto sería rechazado.
- **Qué hacer:** que el equipo resuelva el conflicto entre ADR-15-01 (sin fotos en el navegador) y ADR-15-02 (foto final obligatoria) antes de implementar.
- **¿Se descarta con certeza?** Sí como no implementado. El conflicto de reglas es real y queda como hallazgo documental.

#### Caso AC8-003 · Limpieza de la copia local tras el envío

- **Salud:** 0 (sin PASSED; C-10).
- **Resultado:** SKIPPED en 24 commits desde `8d11c4c`.
- **Veredicto:** No implementado.
- **Por qué:** no hay copia local que borrar.
- **Observaciones de la prueba:** el envío exitoso responde con una redirección al panel. Para borrar la copia, el navegador tendrá que distinguir esa redirección de la de un rechazo, que hoy es la misma (ver AC8-004).
- **Qué hacer:** `sin_passed` hasta implementar.
- **¿Se descarta con certeza?** Sí.

#### Caso AC8-004 · Envío diferido de un bloque ya registrado

- **Salud:** 0 (sin PASSED; C-10).
- **Resultado:** SKIPPED en 24 commits desde `8d11c4c`.
- **Veredicto:** No implementado.
- **Por qué:** no hay envío diferido.
- **Observaciones de la prueba:** el servidor ya no duplica: AC4-002 lo prueba. Pero responde al segundo envío con la misma redirección `302` a `/apoyo/?fecha=…` que a un envío aceptado (vista `checkout`, rama `POST` con `registro`). Un envío diferido no sabría que fue rechazado, y el criterio pide que "se rechaza".
- **Qué hacer:** al implementar, que el servidor responda al envío repetido con un aviso o un código propio, y que el caso lo afirme.
- **¿Se descarta con certeza?** Sí como no implementado. El riesgo de un rechazo silencioso queda para el diseño.

---

## 7. Salud global recalculada

Calculada con la reimplementación M1 sobre el mismo CSV:

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (todos, sin excluir nada) | 34 | 70,24 (informe: 70) |
| Regla del protocolo: excluir los 4 no implementados (`sin_passed`) y dejar los 4 defectos en 0 (`!sin_passed`) | 30 | **79,60** |
| Solo los tests con algún PASSED (antigua exclusión de todos los `sin_passed`) | 26 | 91,85 |
| Los 26 tests, sin las métricas de memoria (C-1, C-2) | 26 | **100,00** |
| Regla del protocolo, sin memoria | 30 | 86,67 |
| Regla de la herramienta, sin memoria | 34 | 76,47 |
| Cualquiera de los anteriores con `consultas_db` = lectura + escritura | — | sin cambio: ningún test baja por conteos (C-3) |

Ninguno de los 26 tests queda bajo 100 en el escenario sin memoria. La lectura correcta de este 100 no es "sin costo nuevo", porque la mediana absorbió el escalón de `72ac1e6` (C-3):

- con el informe truncado en `69c938b`, AC2-004 habría tenido 41, AC3-005 y AC4-001 50, y AC5-001 y AC5-002 40;
- ese escalón es V, esperado por AC4-004, y su forma es R-1.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Prioridad |
| --- | --- | --- | --- | --- |
| 1 | Reportar D-1: contar la ausencia del check-out en `inasistencias()`, una vez por reserva, y reflejarla en `estado_clave` | Desarrollo, `solicitudes/models.py` | AC6-001, AC6-003, AC6-004 | Alta |
| 2 | Reportar D-2 y decidir la vista del administrador con los pendientes | Desarrollo y equipo, `uso/views.py` o una vista de administración | AC7-002 | Alta (a confirmar, S-3) |
| 3 | Decidir si `sin_passed` vuelve a excluir o si se cambia el protocolo | Equipo, `qa-metricas` o protocolo | C-10 | Alta para la lectura del informe |
| 4 | Que `conftest.py` conserve el historial si el CSV tiene columnas extra | `src/conftest.py` | C-12 | Alta (riesgo de pérdida de datos) |
| 5 | Piso de tolerancia de memoria ≥ 8 KB, memoria en todas las repeticiones y control vacío | `qa-metricas`, runner | C-1 (13 tests) | Alta |
| 6 | Precargar en la sesión lo que se carga una vez: `Image.init()`, una petición por cliente, plantillas | `src/conftest.py` y Setup de los tests | C-2 | Media |
| 7 | Alerta de cambio de nivel por commit aunque la mediana lo absorba, y tolerancia mínima en conteos | `qa-metricas` | C-3 | Media |
| 8 | Agregar a AC6-002 `registro.asistio is True` | AC6-002 | Posible FP del resultado | Media |
| 9 | Fijar `403`, calcular el plazo desde el criterio y agregar el no-reinicio en AC4-003 | AC4-003 | Posible FP del resultado | Media |
| 10 | Control positivo de filas en AC7-004, y oráculo literal de pendiente en AC7-002 y AC7-003 cuando exista la vista | AC7-002, AC7-003, AC7-004 | Posibles FP del resultado | Media |
| 11 | Variantes de E9: foto final obligatoria (ADR-15-02), observaciones finales mínimas, JPEG y WebP, `foto_integridad` | AC3-001, AC3-004, AC2-005 | Huecos de cobertura | Media |
| 12 | Resolver el conflicto entre ADR-15-01 (sin fotos en el navegador) y ADR-15-02 (foto final obligatoria), y el rechazo silencioso del segundo envío | Equipo; AC8-002, AC8-004 | Diseño de AC8 | Media |
| 13 | Bordes con reloj fijado: término exacto del bloque, bloque de hoy antes del término, 5 MB exactos | AC1-001, AC1-003, AC3-003, AC7-004 | Huecos de cobertura | Baja |
| 14 | Mover `_envio()`, `_codigo()`, `Checkout.objects.get`, el envío de AC3-005 y el cambio de listado de AC4-004 fuera de Ejecución; quitar los `follow=True` | Tests de la sección 6 | C-5, C-6 | Baja |
| 15 | Fijar el reloj de la suite en un día hábil | `test_checkout_de_constancia.py` o `conftest.py` | C-14 | Baja |
| 16 | Quitar la aserción vacía `segundo != primero` | AC4-001 | Oráculo vacío | Baja |
| 17 | Comprobar el tercer envío de AC2-004, la omisión de todos los ítems en AC2-002 y los literales en AC2-003 y AC5-003 | AC2-002, AC2-003, AC2-004, AC5-003 | Oráculos incompletos | Baja |
| 18 | Restaurar el listado en el Teardown de AC4-004 | AC4-004 | Estado residual | Baja |
| 19 | Reportar R-1: `bulk_create`, sin `atomic` anidado y sin lecturas repetidas | Desarrollo, `uso/checkout/services.py` y `views.py` | R-1 | Baja |
| 20 | Etiquetas según 5.5 y 7.3; corregir ADR-15-03, ADR-G-12, ADR-G-05 y `docs/uso.md` | `.md` de la historia, ADR, manual | C-11 | Baja |
| 21 | Fecha del commit en el informe y filas copiadas fuera de σ | `qa-metricas` | C-7, C-8 | Baja |

---

## 9. Referencias

- Protocolo QA (`docs/tests/protocolo-qa.md`):
  - 4.2 (etiquetas), 4.3 (datos posibles), 5.3 (oráculos), 5.4 (historial), 5.5 (casos sin implementar);
  - 6.3 (cuidados), 6.4 (cálculo de salud);
  - 7.1 a 7.4 (auditoría, falsos positivos conocidos, `sin_passed`, reproducción);
  - 9.1 (prioridades).
- Decisiones de US-15 (`docs/adr/adr-us-15-checkout-de-constancia.md`):
  - ADR-15-01: reglas de AC8. Casos AC8-001 a AC8-004.
  - ADR-15-02: reglas de evidencia. Casos AC2-005 y AC3-001 a AC3-003.
  - ADR-15-03: el autor puede editar durante 10 minutos. Caso AC4-003.
  - ADR-15-04: solo se prueba el listado inicial. Casos AC1-002 y AC4-004.
- Decisiones generales (`docs/adr/adr-general.md`):
  - ADR-G-05: qué cuenta como inasistencia, por reserva. Casos AC6-001 a AC6-004.
  - ADR-G-12: concurrencia simulada en secuencia. Revisada: no lista AC4-002.
  - ADR-G-13: pruebas en el navegador. Casos AC8.
- Commits de `main` citados:
  - `e940d8f`, `2865189` (PR #42), `0036d3b` (commit directo), `8d11c4c` (#43), `da01bef` (#44);
  - `29a9106` (#45), `48375c8` (#46), `b906a21` (#47), `b706282` (#48), `e61af05` (#49);
  - `2aa7fc9` (#51), `be6edc7` (#52), `561bba1` (#53), `d7a12ff` (#54), `72ac1e6` (#50);
  - `0190b2b` (#55), `725d165` (#56), `9d2b77c` (#57), `fe9d8f1` (#58), `50acfac` (#59);
  - `63c714a` (#60), `e6f50ac` (#62), `287be7d` (#61), `69c938b` (#63), `eed76db` (#64);
  - `7770bef` (#65), `d9c19fc` (#66).
- Commits de la rama citados: `5027214` (aplica las decisiones de los ADR a criterios y casos) y `91a84e5` (quita US-20 de los documentos QA y mueve sus ADR a US-15).
- Herramienta: `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`); commit `c7d06e8` (quita la exclusión de `sin_passed`) y `c713343` (último, sin cambios en el motor).
