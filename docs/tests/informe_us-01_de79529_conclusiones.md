# Conclusiones del cruce: informe US-01 (de79529) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-21 |
| Rama | `fix/casos-prueba` (sobre `main` en `de79529`, 34 commits por delante) |
| Informe analizado | `docs/tests/informe_us-01_de79529.md` (51 tests, 66 commits, salud global 76/100, 0 excluidos por etiqueta) |
| Datos crudos | `docs/tests/1-us-01.csv` (13 877 líneas, 20 columnas) |
| Casos documentados | `docs/tests/us-01-inicio-de-sesion.md` |
| Implementación de las pruebas | `src/personas/tests/test_inicio_de_sesion.py` |
| Código revisado (solo lectura) | `src/personas/views.py` (`entrar`, `_con_error`, `_registrar_fallo`); `src/personas/templates/personas/_formulario_ingreso.html`; `src/personas/models.py` (`Usuario.save`, `get_by_natural_key`, `impedir_quedar_sin_administrador`); `src/configuracion/models.py` (`Parametros.cargar`); `src/oev/urls.py` (ruta `login/`); `src/oev/settings.py` (`MIDDLEWARE`, base de datos); `src/conftest.py`; `src/utiles_pruebas.py` (`cliente`, `crear_usuario`) |
| Motor de salud revisado | `../qa-metricas`: `src/domain.js` y `config.json` (HEAD `1ab233f`) |
| Heredado del ciclo anterior | 4 Observaciones QA; 2 Notas `Ajuste de salud:`, 0 `Posible falso positivo:`, 0 `Costo explicado:`, 0 `Depende de ADR` (además, 12 Notas `Pendiente de implementación`) |
| Supuestos | (1) Historia US-01 en `de79529`, que es el último commit del informe, del CSV y de `main`. (2) El `.md` tiene cambios sin commit que solo agregan la etiqueta `sin_db` a 9 casos; son del pipeline 2 y son los que usó la herramienta, así que se toman como el `.md` vigente. (3) El N de `memoria_final_mb` de AC3-002 se calcula con los saltos ajenos netos (80) y no solo con los positivos (90), para que una regresión propia siga restando. (4) Las reproducciones E corren en SQLite y en un solo proceso; los N salen de las cifras del CSV, y E confirma el commit, el signo y la causa. (5) El escenario «sin C-1» de la sección 7 resta a la memoria lo que mide E3 (4,7 KB de pico y 4,6 KB de final desde `9d2b77c`), sin volver a medir. |

Este documento es la única salida del pipeline 3. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta: cada hallazgo lleva su destino y lo aplica el pipeline 4 (`docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`).

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-5)
5. Defectos reales (ninguno) y observaciones reales menores (R-1)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-01? Un **falso positivo de salud** es una métrica baja que no se debe a US-01: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Los veredictos y los destinos son los del pipeline 3 del ciclo QA (`docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, sección 10). Cada punto de «Qué hacer» empieza con su destino: A.1 Observación QA, A.2 corrección por código, A.3 `posible_falso_positivo`, A.4 Nota y ajuste de salud, A.5 ADR, A.6 informe rezagado, B pendientes de la herramienta.

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n, con su tipo: FP, X, V, documental u operativo) y cada test las cita. Los defectos reales son D-n y las observaciones reales menores R-n (sección 5).

---

## 2. Resumen

1. **De los 51 tests, 29 son sanos y 12 no están implementados.** Los demás: 8 tienen resultado real con salud FP, 1 tiene un defecto real menor (R-1, en AC4-001) y 1 es un posible falso positivo del resultado (AC3-006). Ninguno tiene resultado real con costo necesario.
2. **No hay defectos reales nuevos, y los tres del ciclo anterior están corregidos.** D-1 (AC5-009, Crítica), D-2 (AC2-004, Media) y D-3 (AC1-003, Media) los corrigió `0ee34aa` (#67), y E4 lo confirma fuera de pytest: las variantes con espacios cuentan y bloquean, el formulario declara `method="post"` y `/login/?next=` conserva el destino. R-1 (Baja) sigue: cada intento fallido lee `Parametros` dos veces (E1, desde `b7b9a84`).
3. **La salud baja sale de los 12 casos sin implementar, y ninguna baja es una regresión de US-01.** Esos 12 casos tienen 0 y llevan la global de 99 a 76. Entre los implementados, la peor salud es la de AC3-002 (77), que mide `/solicitar/` (US-02), con el código que le agregaron US-17, US-10, US-03, US-05, US-02 y US-04 (C-2). El único commit propio que mueve las métricas en la ventana, `0ee34aa`, baja las consultas en 17 tests (de 1 a 4 por test). La subida propia de `b7b9a84` (R-1) ya la absorbió la mediana. Los 99 y 98 de 7 tests vienen de la memoria: cada test construye la cadena de middleware dentro de la Ejecución (C-1), y además se acumulan saltos ajenos menores que la tolerancia.
4. **La salud global queda así: 76 en la herramienta, 75,86 en M1, 99,72 prevista y 99,87 sin artefactos.** La herramienta da 76/100. M1 reproduce 75,86 → 76 y los 51 tests, sin diferencias. La prevista tras el consumo (`sin_implementacion` en 12 casos y el ajuste nuevo de AC3-002) es 99,72 → 100, en 39 tests. Sin el artefacto demostrable C-1 queda en 99,87 → 100.
5. **Hay un posible falso positivo del resultado: AC3-006.** Su aserción `puerta_a.status_code in (200, 302)` acepta los dos comportamientos opuestos de la puerta con una sesión abierta. Lo decide ADR-01-05, que sigue Propuesto.
6. **Lo heredado se resuelve así:**
   - La Nota de ajuste de AC3-002 se vuelve a proponer con N nuevos: `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_80`. Hoy sus etiquetas no están en el campo 8, así que la herramienta no las aplicó.
   - La Nota de ajuste de AC4-007 se quita: el caso da 100 sin ajuste, y su texto sobre los SAVEPOINT ya no corresponde.
   - No había posibles falsos positivos heredados.
   - Las Observaciones QA de AC1-003, AC2-004 y AC5-009 ya no corresponden: el defecto no está.
   - La de AC4-001 (R-1) sigue, con la cifra y el commit actualizados.
7. **No hay riesgos operativos.**
   - El CSV no tiene filas ajenas a la medición: sus 66 commits son la primera línea de `main` (script 12.3).
   - Las 706 filas copiadas difieren de las reales del mismo código en 3,0 KB como máximo (M4).
   - Hay un pico global transitorio de memoria (+1,88 MB en 33 tests, solo en `561bba1` y `d7a12ff`) que no afecta la salud (C-3).
   - La integridad se comprobó al final: los 53 archivos vigilados quedaron sin cambios (sección 3).

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación en Python de `src/domain.js` y `config.json`: tolerancias, mínimo especial con persistencia 2, escala relativa (r = 0,5, 0,25 en memoria y 1 en tiempos), duplicadas absolutas, filas copiadas fuera de los conteos y la memoria, y `sin_db` del campo 8 | Reproduce los 51 puntajes y la global 75,86 → 76 sin diferencias. Con ella se calculan la sección 7 y los N de AC3-002 |
| M2 | Serie por commit de cada métrica y commit de cada salto (scripts 12.1 y 12.3), con `git show --stat` de cada commit | R: `b7b9a84` (#25) suma en cada intento fallido la lectura de `Parametros` que arma el aviso. Con una cuenta existente, esa lectura repite la de `_registrar_fallo` (R-1): AC2-003 +3, AC4-008 +10 (5 de ellas repetidas), AC5-002 +4, AC5-006 +7 y AC5-007 +5. La mediana ya la absorbió. X: la serie de `/solicitar/` en AC3-002, de 20 a 31 consultas, con 10 saltos ajenos (C-2); `2aa7fc9` (#51) suma +1 lectura a AC4-007. FP: el escalón global de memoria de `9d2b77c` (#57), de +4,7 KB de mediana en 36 tests (C-1), y el pico transitorio de `561bba1`/`d7a12ff` (C-3). Propio favorable: `0ee34aa` (#67) baja de 1 a 4 consultas en 17 tests. Hipótesis de la sección 7 de qa-3 descartadas con estos datos: conteos sin tolerancia (los únicos saltos de conteo ajenos que quedan bajo 100 son los de AC3-002), lecturas de verificación en Ejecución (las de AC3-003, AC3-006, AC4-009, AC5-001, AC5-002, AC5-005, AC5-006, AC5-009 y AC5-011 son constantes y sus Notas ya las explican) y filas ajenas (0) |
| M3 | Tramos de resultado por commit con su mensaje (script 12.2) | Anacronismo en todos los tests: `ERROR` de colección e `ImportError` de `e940d8f` a `47e7649`, y `NoReverseMatch` de `login_solicitante` de `435667d` a `945a7bd`, antes de la puerta de `283a6c6` (#16). Cambio de literal: el grupo AC3-003, AC4 y AC5 falla de `283a6c6` a `23d383d` con el aviso anterior, y pasa desde `b7b9a84` (#25, «un solo aviso»). AC1-003, AC2-004 y AC5-009 fallan siempre con la aserción del oráculo de `283a6c6` a `d9c19fc` (49 commits) y pasan desde `0ee34aa` (4 commits): eran D-3, D-2 y D-1. Los 12 `skip` («Pendiente de implementación») van de `435667d` a `de79529` sin ningún FAILED (sección 8 de qa-3) |
| M4 | Ruido de memoria: 706 pares de fila real y fila copiada del mismo commit, sobre código idéntico | Diferencia de memoria: mediana 0,33 KB, p90 1,2 KB, p99 2,3 KB y máximo 3,0 KB; 0 pares sobre el piso de 8 KB. El piso de la herramienta alcanza para US-01 |
| M5 | Lectura completa del `.md` (51 casos), del `.py` (51 funciones) y del código de `main` que ejercitan | Fases y oráculos revisados con qa-1 (7.2, 7.3 y 8.4 a 8.6). Hallazgos: ningún caso precarga la cadena de middleware (C-1); AC3-002 no carga `Parametros` en el Setup y no fija la fecha (C-2); el oráculo de AC3-006 acepta `200` o `302` |
| E1 | Sonda Django fuera de pytest (`DB_ENGINE=sqlite3`), un ingreso válido y uno fallido con cuenta existente, en 25 commits | En `de79529`, el válido hace 6 consultas (3 lecturas, 3 escrituras) y el fallido 5 (4 lecturas, 1 escritura, 1 duplicada: `SELECT configuracion_parametros` dos veces). Por commit: el fallido pasa de 4 a 5 en `b7b9a84`, con `Parametros` de 1 a 2 lecturas, y el válido de 7 a 6 en `0ee34aa` |
| E2 | AC3-002 petición por petición en 25 commits, y en `de79529` como lo hace el test (`Client()` sin precarga y sin `Parametros` en el Setup) | GET `/solicitar/`: 8 consultas en `aacc396`, 11 en `f6ba198`, 14 en `dc057b4`, 11 en `78208b6`, 13 en `2865189`, 14 en `8d11c4c`, 15 en `da01bef`, 16 en `29a9106`, 17 en `d7a12ff`, 18 en `7770bef`, 19 en `5f55e1f` y 20 en `758fc2d`. El POST de ingreso pasa de 7 a 6 en `0ee34aa`. El POST `/logout/` (4) y el GET tras cerrar (0) son constantes. Como el test: 31 consultas (25 lecturas, 6 escrituras), igual que el CSV; la sexta escritura es un `INSERT configuracion_parametros` dentro de GET `/solicitar/` |
| E3 | Memoria de la primera petición con un `Client()` nuevo frente a uno con `client.handler.load_middleware()`, en 25 commits | Con el cliente nuevo, el pico sube de 44,8 KB (`725d165`) a 49,5 KB (`9d2b77c`) y el final de 9,9 a 14,5 KB. Con el cliente precargado, el pico pasa de 37,5 a 37,6 KB y el final de 2,9 a 3,0. La construcción de la cadena cuesta unos 7,3 KB de pico y 6,9 KB de final antes de `9d2b77c`, y 11,9 y 11,5 KB después |
| E4 | D-1, D-2 y D-3 en `de79529` | `/login/?next=/solicitar/` responde `301` a `/solicitante/entrar/?next=/solicitar/`. El formulario es `<form id="ingreso" method="post" hx-post=…>`. Las variantes con espacios, tabulador, NBSP, mayúsculas y salto de línea cuentan como intentos y bloquean, y una cuenta bloqueada rechaza `' x'`, `'X  '`, `'\xa0x'` y `'x\n'` con `200`, sin `HX-Redirect`. Sin htmx, el ingreso válido responde `204` con `HX-Redirect` y sin `Location`, y el fallido devuelve el fragmento sin `<html>` |
| E5 | Ingreso de una cuenta inactiva con la clave correcta (AC4-007) en `e61af05`, `2aa7fc9`, `d9c19fc`, `0ee34aa` y `de79529` | Pasa de 5 a 6 consultas en `2aa7fc9`: un `SELECT personas_usuario` más al guardar la cuenta inactiva (la lectura de la regla del último administrador; SQLite la emite sin `FOR UPDATE`). La cuenta inactiva suma un intento (`UPDATE personas_usuario`), que es lo que trata ADR-G-17 |
| E6 | Memoria del escenario de AC5-006 en `e61af05`, `2aa7fc9`, `be6edc7` y `de79529` (primera corrida del proceso) | En `2aa7fc9` el final sube de 156,6 a 161,5 KB (+4,9 KB) y el pico de 765,8 a 770,5 KB. El CSV marca +10,8 KB en el final: E confirma el commit y el signo, no el tamaño |
| E7 | Memoria de la Ejecución de AC3-002 en 19 commits | El pico sube +72,2 KB en `7770bef` (665,2 → 737,4); el CSV marca +101,1 KB. `0ee34aa` (US-01) no la mueve (738,0 → 738,0). La serie de E tiene además saltos que el CSV no tiene (`725d165` +52 KB, `758fc2d` −48 KB) |
| E8 | GET `/solicitar/` en `de79529` con la fecha fija (`timezone.now`) en 5 días | Las consultas no cambian (21). La página pasa de 21 778 bytes (20 al 23 de diciembre) a 19 534 (26 de diciembre) y a 16 418 (10 de marzo), y el pico de 608,6 a 598,3 KB: lo que AC3-002 mide depende del día en que corre |
| P1 | `pytest -m us01` en una copia del repositorio, 3 veces, por turnos, con SQLite | Las 3 corridas dan 39 passed y 12 skipped, igual que la última columna del informe (117 filas PASSED y 24 SKIPPED en `de79529`). La copia da para AC3-002 31 consultas, 25 lecturas, 6 escrituras y 3 duplicadas, igual que el CSV |
| Integridad | `LC_ALL=C sha256sum -c` de los 53 archivos vigilados (`docs/tests/*.md`, `docs/tests/*.csv`, `docs/adr/*.md`, `src/conftest.py`, `src/utiles_pruebas.py`, `pytest.ini`) | 53 OK. La copia del proyecto se borró |

**Límites del método.**

- Las reproducciones corren en SQLite y en un solo proceso, y la herramienta mide en PostgreSQL y con un proceso por test. Los conteos coinciden (E2 y P1 dan las 31 consultas del CSV), pero la memoria no. E confirma el commit y el signo de los saltos de memoria: `7770bef` en AC3-002 y `2aa7fc9` en AC5-006. El tamaño no coincide (72 frente a 101 KB, y 4,9 frente a 10,8 KB), y la serie de E tiene saltos que el CSV no tiene. Por eso los N se calculan con el CSV, y solo se ajusta donde el commit es ajeno con certeza.
- E1 y E3 miden la memoria después de otras peticiones del mismo proceso. Un costo que se inicializa al primer uso no se ve ahí, y por eso E no reproduce el pico de `561bba1` (C-3).
- `SELECT … FOR UPDATE` no se puede ver en SQLite. E5 ve la lectura extra, pero no la cláusula.
- El comportamiento sin JavaScript de E4 se probó sin la cabecera `HX-Request`, no con un navegador real.

---

## 4. Causas transversales

### C-1. La cadena de middleware del cliente se construye dentro de la Ejecución (FP)

**Qué pasa.** Todos los casos crean el cliente con `Client()` en el Setup, sin `client.handler.load_middleware()`. El `conftest.py` precalienta un `ClientHandler` propio, pero cada `Client` nuevo construye su cadena de middleware en su primera petición, y esa petición cae en la Ejecución. Es un costo constante mientras la cadena no cambia. Cuando un commit cambia el middleware, como `9d2b77c` (#57) al agregar WhiteNoise, la memoria de todos los tests sube a la vez aunque US-01 no cambió. `src/utiles_pruebas.py` ya tiene la función `cliente()`, que precarga la cadena «para que no la mida la Ejecución», pero este `.py` no la usa.

**Tests afectados.** Los 51 casos crean el cliente así; en los 39 que corren, la memoria sube en `9d2b77c`. La salud baja en AC4-008, AC5-001, AC5-002, AC5-006, AC5-008, AC5-010 y AC6-005, y en AC2-003, AC4-005 y AC5-011 queda en 98 o 99 en alguna métrica, aunque esos tests dan 100.

**Evidencia.**

- En `9d2b77c` la memoria sube +4,7 KB de mediana en 36 tests. En los tests con dos clientes sube más: AC5-008 (`cliente_navegador_2`) +11,4 KB de pico y +9,6 de final.
- E3: con el cliente nuevo, la primera petición sube +4,7 KB de pico y +4,6 KB de final en `9d2b77c`. Con la cadena precargada sube 0,1 KB.
- M1 sin ese escalón: AC5-001, AC5-002, AC5-008, AC5-010 y AC6-005 llegan a 100, y AC4-008 y AC5-006 quedan en 99.

**Cómo comprobarlo.** Correr `e_sonda.py` (E3) en `725d165` y `9d2b77c`: la diferencia aparece solo con el cliente nuevo. En el ciclo siguiente, con la corrección aplicada, el escalón de `9d2b77c` debe desaparecer de la memoria de US-01.

**Destino.**

- A.2: en el Setup de los 51 casos, crear el cliente con `cliente()` de `src/utiles_pruebas.py` en lugar de `Client()`. Los casos con dos clientes (AC5-007, AC5-008) lo hacen con los dos. El guion nuevo del Setup, igual en el `.md` y en el `.py`, es: «Cliente HTTP (`client`) con la cadena de middleware ya cargada (`cliente()`), sin sesión autenticada.» No lleva ajuste de salud: la corrección se mide en el ciclo siguiente.
- B: es evidencia para P-1 de `pendientes-calculo-de-salud.md`. La causa del salto global de `9d2b77c` es la cadena de middleware de cada `Client` nuevo, que el precalentamiento del `conftest.py` no cubre. El test de control de P-1 la vería solo si hace una petición con un `Client` nuevo.

### C-2. Páginas de otras historias dentro de la Ejecución (X)

**Qué pasa.** Algunos casos navegan a páginas de otras historias dentro de la Ejecución, y la medición incluye el código de esas páginas:

- AC3-002 abre `/solicitar/` (US-02) con sesión para probar que la sesión persiste.
- AC3-004 abre `/solicitar/mis-solicitudes/` (US-09) sin sesión.
- AC3-006 abre `/solicitar/` como Validador.
- AC3-007 abre `/` (US-08).

En los tres últimos la respuesta es una redirección barata y el costo es constante, con salud 100. En AC3-002, `/solicitar/` responde `200` y crece con cada historia que agrega algo a esa página. Además, en AC3-002:

- el Setup no carga `Parametros`, así que la primera lectura de `/solicitar/` lo inserta dentro de la Ejecución (qa-1, 7.2);
- el contenido de la página depende de la fecha en que corre el test (E8).

**Tests afectados.** AC3-002 (salud 77). AC3-004, AC3-006 y AC3-007 solo en el costo constante.

**Evidencia.**

- E2: GET `/solicitar/` va de 8 a 20 consultas en 12 commits, todos ajenos a US-01: `f6ba198` (#19, US-02), `dc057b4` (#23, US-17), `78208b6` (#27, US-09), `2865189` (#42, US-10), `8d11c4c` (#43), `da01bef` (#44, US-03), `29a9106` (#45, US-05), `d7a12ff` (#54, US-02), `7770bef` (#65), `5f55e1f` (#68, US-02) y `758fc2d` (#69, US-04).
- El único commit propio, `0ee34aa`, baja el POST de ingreso de 7 a 6.
- Ninguno de los commits ajenos toca `entrar`, `_formulario_ingreso.html` ni `forms.py` del ingreso. `2865189`, `29a9106` y `2aa7fc9` agregan vistas nuevas en `personas/views.py`, pero no cambian `entrar`.
- E7: `7770bef` sube el pico de AC3-002, y `0ee34aa` no lo mueve.
- E2, igual que el test: 31 consultas, y la sexta escritura es el `INSERT configuracion_parametros`. Es constante en toda la serie: el CSV y la sonda con `Parametros` precargado difieren siempre en 1.
- E8: con la fecha fija, la página pasa de 21 778 a 16 418 bytes, y el pico de 608,6 a 598,3 KB.

**Cómo comprobarlo.** `e_sonda.py` (E2) en dos commits seguidos de la lista, y `e_fecha.py` (E8) con dos fechas.

**Destino.**

- A.4 en AC3-002: navegar a una vista protegida es la acción bajo prueba (la persistencia de la sesión no se puede afirmar sin una petición), así que no se saca de la Ejecución. Se reescribe la Nota con los N de la sección 6 y se agregan las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_80`.
- A.2 en AC3-002, por dos falsos positivos distintos del que se ajusta:
  - agregar al Setup el guion «Parámetros del sistema con valores por defecto (`Parametros.cargar()`).», como en AC4-001;
  - fijar la fecha con `mock.patch` sobre `django.utils.timezone.now`, como en AC5-005, con el guion «Reloj fijo en un lunes hábil a las 10:00 (`mock.patch` de `timezone.now`).»

  La primera saca de la Ejecución una escritura constante. La segunda evita que una corrida en otro día mueva la memoria sin que cambie el código. Ninguna de las dos reemplaza el ajuste.

### C-3. Pico global transitorio de memoria en `561bba1` y `d7a12ff` (FP)

**Qué pasa.** En `561bba1` (#53, US-12) la memoria de 33 tests sube +1,88 MB. Sigue así en `d7a12ff` (#54) y vuelve en `72ac1e6` (#50, US-20). Las dos corridas se hicieron a distinta hora (15:01 y 15:16 del 2026-12-20), así que no es una corrida suelta.

**Tests afectados.** 33 tests en esos dos commits, entre ellos AC3-002 (2 585 KB de pico), AC4-008, AC4-009, AC5-006 y AC5-007. La salud no cambia: una subida no fija el objetivo, la mediana la ignora y el mínimo especial solo mira bajadas.

**Evidencia.** M2: la serie de cada test vuelve a su nivel en `72ac1e6`. E1 y E3 no lo reproducen en `561bba1` ni en `d7a12ff`, pero miden después de otras peticiones del mismo proceso (límites del método). La causa no está identificada.

**Cómo comprobarlo.** Medir la primera petición de un proceso nuevo en `2aa7fc9` y `561bba1`, con un test por proceso como el runner.

**Destino.**

- B: es evidencia para P-1. Un salto global de dos commits que el código de US-01 no explica es lo que el test de control vacío debería detectar.
- Nada en los tests.

### C-4. Ventana corta tras la corrección de `0ee34aa` (documental)

**Qué pasa.** AC1-003, AC2-004 y AC5-009 pasan solo en los 4 últimos commits (`0ee34aa`, `5f55e1f`, `758fc2d` y `de79529`). Antes fallaban siempre con la aserción del oráculo (D-3, D-2 y D-1 del ciclo anterior). Con 4 commits el objetivo es la mediana de 4 valores casi iguales, así que su 100 es «por construcción». AC1-003 y AC2-004 llevan `sin_db`: solo cuentan el tiempo y la memoria.

**Tests afectados.** AC1-003, AC2-004 y AC5-009.

**Evidencia.** M3: tramos FAILED de `283a6c6` a `d9c19fc` (49 commits) y PASSED de `0ee34aa` a `de79529` (4 commits).

**Cómo comprobarlo.** Ver la misma salud en el ciclo siguiente, con más commits PASSED.

**Destino.** Ninguno: no cambia el veredicto (qa-3, sección 7: «A.3 si cambia el veredicto; si no, solo se dice»).

### C-5. Notas, Observaciones QA y ADR heredados desactualizados (documental)

**Qué pasa.**

- Las Observaciones QA de AC1-003, AC2-004 y AC5-009 describen defectos que `0ee34aa` corrigió.
- La de AC4-001 cita `d9c19fc` y «7 consultas». En `de79529` son 5 (E1, y el CSV de AC4-001).
- La Nota de AC3-002 propone N calculados en `d9c19fc` y sus etiquetas no están en el campo 8.
- La Nota de AC4-007 habla de SAVEPOINT, que el `conftest.py` ya no cuenta, y el caso da 100 sin ajuste.
- ADR-01-03 y ADR-01-04 dicen «hoy falla» en sus casos afectados, y ya no fallan. ADR-01-04 no dice que, sin htmx, el ingreso válido responde `204` sin `Location` (E4).

**Tests afectados.** AC1-003, AC2-004, AC3-002, AC4-001, AC4-007 y AC5-009.

**Evidencia.** M3 (tramos de esos tests), E1, E4, M1 (AC4-007 da 100 sin etiquetas) y la lectura de `docs/adr/adr-us-01-inicio-de-sesion.md`.

**Cómo comprobarlo.** Comparar cada texto con la sección 6 de este informe.

**Destino.**

- A.1: quitar la Etiqueta y la Observación QA de AC1-003, AC2-004 y AC5-009, y actualizar la de AC4-001 (R-1).
- A.4: reescribir la Nota de AC3-002 y quitar la de AC4-007.
- A.5: actualizar ADR-01-03 y ADR-01-04 (sección 6, AC1-003 y AC2-004).

---

## 5. Defectos reales y observaciones reales menores

No hay defectos reales en `de79529`. Los tres del ciclo anterior están corregidos en `0ee34aa` (#67) y E4 lo confirma:

- D-1: las variantes del correo con espacios no contaban como intentos y entraban a una cuenta bloqueada (AC5-009, Crítica).
- D-2: el formulario sin `method` enviaba la contraseña por `GET` sin htmx (AC2-004, Media).
- D-3: `/login/` perdía `?next=` (AC1-003, Media).

### R-1. Cada intento fallido lee `Parametros` dos veces (Baja). Caso AC4-001

**Qué pasa.** Desde `b7b9a84` (#25), un ingreso fallido con una cuenta existente hace 5 consultas en `de79529`, y dos son el mismo `SELECT configuracion_parametros`. Con una cuenta inexistente la lectura se hace una vez. El costo se ve en los tests con muchos fallos:

| Test | Fallos con la cuenta existente | Consultas | Duplicadas |
| --- | --- | --- | --- |
| AC4-008 | 5 de 10 | 40 | 5 |
| AC5-006 | 7 | 56 | 7 |
| AC5-010 | 6 (5 antes del bloqueo) | 46 | 5 |

**Causa.** En `src/personas/views.py`, `_con_error` (línea 55) y `_registrar_fallo` (línea 72) llaman cada una a `Parametros.cargar()` en el mismo intento.

**Reproducción.** E1: el ingreso fallido pasa de 4 a 5 consultas en `b7b9a84`, y la lectura de `Parametros` de 1 a 2. En `de79529` hace 5 consultas (4 lecturas, 1 escritura, 1 duplicada). En el CSV, `b7b9a84` sube AC2-003 +3, AC5-002 +4, AC5-006 +7 y AC5-007 +5: una consulta por fallo con la cuenta existente, y la misma cantidad de duplicadas. AC4-008 sube +10 porque la lectura del aviso entra en sus 10 fallos, pero solo los 5 de la cuenta existente la repiten.

**Corrección.** Cargar los parámetros una sola vez en `entrar` y pasárselos a `_registrar_fallo` y a `_con_error`.

**Impacto.** Una consulta menos por intento fallido. No cambia el bloqueo, los mensajes ni la respuesta. La salud no lo muestra: la subida fue en el primer commit PASSED de varios tests, y en los demás la mediana ya la absorbió (escalón ⤴ con salud 100).

**Destino.** A.1 (Baja) en AC4-001: actualizar la Observación QA con el texto de este apartado. El primer guion queda así: «Defecto real desde `b7b9a84`: cada intento fallido lee `Parametros` dos veces; un ingreso fallido con una cuenta existente hace 5 consultas en `de79529`, y dos son el mismo `SELECT`.»

---

## 6. Análisis test por test

### AC1: Formulario de inicio de sesión

#### Caso AC1-001 · Formulario visible, etiquetado y accesible

- **Salud:** 100 (`sin_db`: solo tiempo y memoria).
- **Resultado:** PASSED en 53 commits, desde `283a6c6` (#16). Antes, anacronismo: colección y `NoReverseMatch` de `login_solicitante`.
- **Veredicto:** Sano.
- **Por qué:** un solo GET a `/solicitante/entrar/` con 155 KB de pico y 146 KB de final, sin escalones de memoria sobre la tolerancia. Las 19 aserciones comprueban el texto del botón, las etiquetas, `type`, `required` y `autocomplete` de los dos campos.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** nada propio (la corrección de C-1 se aplica a todos los casos desde la sección 4).
- **¿Se descarta con certeza?:** sí: oráculo literal del criterio y métricas planas en 53 commits.

#### Caso AC1-002 · Contrato de envío y protección CSRF

- **Salud:** 100 (`sin_db`).
- **Resultado:** PASSED en 53 commits, desde `283a6c6`.
- **Veredicto:** Sano.
- **Por qué:** comprueba que dos POST, uno sin token y otro con un token manipulado, responden `403`, y que `last_login` sigue en `None`, leído en la Verificación. La memoria (206 KB de pico) no tiene escalones.
- **Observaciones de la prueba:** las aserciones del contrato htmx (`hx-post`, `hx-target`, `hx-swap`) fijan la implementación y no el criterio, pero el criterio pide un envío estándar y eso no se puede comprobar sin ellas. Como el caso no corre JavaScript, no prueba que el envío funcione sin htmx (ver AC2-004).
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí: el rechazo CSRF se comprueba con la respuesta y con la base de datos.

#### Caso AC1-003 · Ruta heredada `/login/` con `next`

- **Salud:** 100 (`sin_db`).
- **Resultado:** FAILED de `283a6c6` a `d9c19fc` (49 commits) con `input_next_heredado is not None`; PASSED en 4 commits desde `0ee34aa` (#67).
- **Veredicto:** Sano.
- **Por qué:** `0ee34aa` agregó `query_string=True` a la ruta `login/` de `src/oev/urls.py`, y E4 lo confirma: `/login/?next=/solicitar/` responde `301` a `/solicitante/entrar/?next=/solicitar/`. Su 100 sale de 4 commits (C-4).
- **Observaciones de la prueba:** el destino `next` es `reverse("solicitar")`. Si US-02 cambiara de ruta, el caso seguiría probando lo mismo.
- **Qué hacer:**
  - A.1: quitar la Etiqueta QA (Media) y la Observación QA. El defecto D-3 ya no está.
  - A.5: actualizar ADR-01-03. Su contexto dice que la redirección descarta la query string y que el caso falla; `0ee34aa` aplicó la opción 1 (la ruta es parte de US-01). Falta registrar la decisión.
- **¿Se descarta con certeza?:** sí: el defecto se corrigió en el código y E4 lo comprueba fuera de pytest.

#### Caso AC1-004 · Correo conservado y foco en la contraseña tras un error

- **Salud:** 100.
- **Resultado:** FAILED de `283a6c6` a `29a9106` (28 commits) con `'autofocus' not in …`; PASSED en 25 commits desde `48375c8` (#46, usabilidad del recorrido).
- **Veredicto:** Sano.
- **Por qué:** desde `48375c8` el foco pasa a la contraseña tras el error. El tramo anterior es el comportamiento previo a esa corrección, no un falso positivo. En los 25 commits hace 5 consultas (4 lecturas, 1 escritura, 1 duplicada: la de R-1) sin saltos.
- **Observaciones de la prueba:** la duplicada de R-1 es constante en la ventana PASSED, así que no la ve.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

### AC2: Ocultamiento de la contraseña

#### Caso AC2-001 · Enmascaramiento por defecto

- **Salud:** 100 (`sin_db`).
- **Resultado:** PASSED en 53 commits, desde `283a6c6`.
- **Veredicto:** Sano.
- **Por qué:** comprueba `type="password"` y el valor vacío en el render inicial. Un GET con 156 KB de pico, plano en toda la serie.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC2-002 · Visibilidad solo en el cliente

- **Salud:** 100 (`sin_db`).
- **Resultado:** PASSED en 53 commits, desde `283a6c6`.
- **Veredicto:** Sano.
- **Por qué:** fija el contrato Alpine (`x-data="{ ver: false }"`, `:type` y `x-model`) y que la casilla no tenga `name`, así que no viaja en el POST. Un GET plano en memoria (155 KB).
- **Observaciones de la prueba:** el oráculo repite los atributos de Alpine. Sin un navegador no hay otra forma de comprobar que la casilla opera en el cliente; el criterio se cubre con que la casilla no tenga `name` y que no esté `checked`.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC2-003 · La contraseña no se expone tras un error

- **Salud:** 100 (`memoria_peak_mb` 99 y `memoria_final_mb` 99, que redondean a 100).
- **Resultado:** PASSED en 53 commits, desde `283a6c6`.
- **Veredicto:** Sano.
- **Por qué:**
  - Las consultas suben de 12 a 15 en `b7b9a84`: tres fallos con una lectura extra de `Parametros` cada uno (R-1). La mediana ya las absorbió.
  - La memoria está 9,1 KB sobre el objetivo, y 5,5 KB de eso es el escalón de `9d2b77c` (C-1).
- **Observaciones de la prueba:** ninguna. Busca la clave en el cuerpo, en su versión escapada y en las cabeceras.
- **Qué hacer:** nada propio (C-1 en la sección 4).
- **¿Se descarta con certeza?:** sí.

#### Caso AC2-004 · Credenciales solo por POST

- **Salud:** 100 (`sin_db`).
- **Resultado:** FAILED de `283a6c6` a `d9c19fc` (49 commits) con «El formulario no declara method=post…»; PASSED en 4 commits desde `0ee34aa`.
- **Veredicto:** Sano.
- **Por qué:** `0ee34aa` agregó `method="post"` al formulario (E4). Su 100 sale de 4 commits (C-4).
- **Observaciones de la prueba:**
  - El caso comprueba el atributo y que un GET con credenciales no autentica. No comprueba que el ingreso sin htmx funcione: E4 muestra que el POST válido sin htmx responde `204` con `HX-Redirect` y sin `Location`, así que el navegador no navega. El formulario de error vuelve sin `<html>`.
  - La contraseña ya no queda en la URL, que es lo que pide el criterio. Que el ingreso funcione sin JavaScript es la pregunta de ADR-01-04.
- **Qué hacer:**
  - A.1: quitar la Etiqueta QA (Media) y la Observación QA. El defecto D-2 ya no está.
  - A.5: actualizar ADR-01-04. Su contexto dice que el formulario solo declara `hx-post`, y ya no es así. Hay que agregar que, sin htmx, el ingreso válido responde `204` sin `Location`. Con la opción 1, la vista tendría que responder `302` cuando no llega `HX-Request`, y AC2-004 o un caso nuevo de AC3 lo probaría.
- **¿Se descarta con certeza?:** sí para el criterio de AC2. El ingreso sin JavaScript queda pendiente de ADR-01-04.

### AC3: Inicio de sesión exitoso

#### Caso AC3-001 · Ingreso válido y redirección al panel

- **Salud:** 100.
- **Resultado:** PASSED en 53 commits, desde `283a6c6`.
- **Veredicto:** Sano.
- **Por qué:** el POST válido baja de 7 a 6 consultas en `0ee34aa` (E1: 3 lecturas y 3 escrituras, sin duplicadas). Es la mejora propia de la corrección de D-1. Comprueba `204`, `HX-Redirect: /solicitar/` y `_auth_user_id`.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC3-002 · Persistencia y cierre de la sesión

- **Salud:** 77. Bajo 100: `consultas_db` 70 (31 frente al objetivo 27), `consultas_lectura` 62 (25 frente a 21), `memoria_peak_mb` 37 (816,4 frente a 697,5 KB) y `memoria_final_mb` 0 (426,7 frente al mínimo especial de 317,8 KB). Con el ajuste propuesto: 97 (97, 96, 94 y 80).
- **Resultado:** PASSED en 53 commits, desde `283a6c6`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:**
  - E2 descompone las 31 consultas: ingreso 6, GET `/solicitar/` 21, cierre 4 y GET tras cerrar 0.
  - Toda la subida está en `/solicitar/` (C-2), con 10 saltos de commits ajenos. El único propio es `0ee34aa` (−1, en el ingreso).
  - Desde que la serie llega al objetivo en `da01bef`, los ajenos suman +5 (`29a9106`, `d7a12ff`, `7770bef`, `5f55e1f` y `758fc2d`, +1 cada uno) sobre una subida de +4. La parte ajena pasa del 100 %, así que N = 90 (tope) en `consultas_db` y `consultas_lectura`.
  - En `memoria_peak_mb` el único salto sobre la tolerancia (8,2 KB) desde el objetivo es `7770bef` (#65), de +101,1 KB sobre una subida de 118,9 KB: 85 %, N = 90. E7 confirma el commit (+72,2 KB en SQLite).
  - En `memoria_final_mb` el objetivo es un mínimo especial que fijó la bajada de `f6ba198` (#19, US-02). Los saltos sobre la tolerancia desde ahí son todos ajenos: `dc057b4` +24,1, `78208b6` −8,2, `2865189` +15,5, `da01bef` +27,5 y `7770bef` +25,6 KB. Netos suman 84,5 KB sobre una subida de 108,9 KB: 78 %, N = 80 (90 si se cuentan solo los positivos, 92,7 KB).
- **Observaciones de la prueba:**
  - El Setup no carga `Parametros`, así que la primera lectura de `/solicitar/` lo inserta dentro de la Ejecución: es la sexta escritura (E2). Es constante y no cambia la salud.
  - La página medida depende de la fecha (E8).
  - Navegar a `/solicitar/` es la acción bajo prueba, así que su costo no se puede sacar de la Ejecución.
- **Qué hacer:**
  - A.4: reescribir la Nota `Ajuste de salud:` con las cifras de este apartado y agregar al campo 8 `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_80`, con la indicación de quitarlas cuando cada métrica dé 100 sin ajuste.
  - A.2: agregar al Setup «Parámetros del sistema con valores por defecto (`Parametros.cargar()`).» y fijar la fecha con `mock.patch` de `timezone.now` (C-2), igual en el `.md` y en el `.py`.
  - B: el mínimo especial de `memoria_final_mb` lo fijó una bajada de otra historia, hace 50 commits, y deja la métrica en 0 aunque US-01 no cambió (sección 7).
- **¿Se descarta con certeza?:** sí para las consultas: E2 atribuye cada salto a su commit y reproduce las 31 consultas del CSV. Para la memoria, el commit y el signo, no el tamaño (límites del método). Por eso el N del final es el conservador.

#### Caso AC3-003 · Correo con mayúsculas o espacios al autenticar

- **Salud:** 100.
- **Resultado:** FAILED de `283a6c6` a `23d383d` (8 commits) con la variante `DOCENTE.PRUEBA@UACH.CL`; PASSED en 45 commits desde `b7b9a84` (#25, «correo sin mayúsculas»).
- **Veredicto:** Sano.
- **Por qué:**
  - El tramo FAILED es el defecto que `b7b9a84` corrigió, no un falso positivo.
  - En `0ee34aa` las consultas bajan de 48 a 44: los 4 ingresos válidos de las variantes hacen una consulta menos cada uno.
  - Lee `client.session` en la Ejecución porque cierra la sesión antes de la variante siguiente. Es una lectura constante y la Nota ya lo explica.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC3-004 · Vuelta al destino `next` tras ingresar

- **Salud:** 100.
- **Resultado:** FAILED de `283a6c6` a `124ae67` (11 commits) con `assert 404 == 302` en la vista protegida; PASSED en 42 commits desde `73fdaab` (#29).
- **Veredicto:** Sano.
- **Por qué:** el tramo FAILED es anterior al comportamiento de la vista de US-09 que el caso usa como destino protegido (`/solicitar/mis-solicitudes/`), no un fallo de US-01. Desde `73fdaab` el ingreso hace 6 consultas tras `0ee34aa` (antes 7), y el GET protegido sin sesión es una redirección barata (C-2).
- **Observaciones de la prueba:** depende de una ruta de US-09 para tener un destino protegido. Si esa ruta cambia, el caso falla sin que cambie US-01. `reverse("mis_solicitudes")` lo haría más estable.
- **Qué hacer:** nada (la dependencia es constante y el caso ya resuelve dinámicamente su propia puerta).
- **¿Se descarta con certeza?:** sí.

#### Caso AC3-005 · Sin redirección abierta

- **Salud:** 100.
- **Resultado:** PASSED en 53 commits, desde `283a6c6`.
- **Veredicto:** Sano.
- **Por qué:**
  - Prueba los cuatro valores maliciosos de `next` (`https://…`, `http://evil.com`, `//evil.com/steal` y `javascript:alert(1)`), y cada uno termina en `/solicitar/`.
  - Las consultas bajan de 44 a 40 en `0ee34aa` (cuatro ingresos válidos).
  - Cierra la sesión en la Ejecución entre un valor y el siguiente, con un costo constante.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC3-006 · Puerta de ingreso con sesión activa

- **Salud:** 100.
- **Resultado:** PASSED en 53 commits, desde `283a6c6`.
- **Veredicto:** Posible FP del resultado.
- **Por qué:**
  - `assert puerta_a.status_code in (200, 302)` acepta los dos comportamientos opuestos de la puerta con sesión del mismo rol, mostrar el formulario o llevar al panel, así que el escenario 1 no puede fallar en ese punto.
  - La salud es real: 26 consultas, con `f6ba198` +4 y `78208b6` −4 en el GET a `/solicitar/` del Validador (C-2), que se compensan.
- **Observaciones de la prueba:**
  - Usa `force_login`, que no ejercita el formulario de US-01.
  - Lee `client.session` y extrae la estructura HTML dentro de la Ejecución. La sesión tiene que leerse antes del `logout`; la extracción podría pasar a la Verificación.
  - El escenario 2 prueba la regla de ADR-G-10 (US-08 AC5).
- **Qué hacer:**
  - A.5: decidir ADR-01-05 (sigue Propuesto) y agregar al caso la Nota «Depende de ADR-01-05.».
  - A.2: después de la decisión, cambiar la aserción por el literal elegido (`200` o `302` hacia `/solicitar/`), y mover `_extraer_estructura(puerta_b…)` a la Verificación.

  No lleva A.3: las demás aserciones son reales y `posible_falso_positivo` las sacaría de la salud.
- **¿Se descarta con certeza?:** no: mientras el criterio no se decida, el escenario 1 no distingue un comportamiento correcto de uno incorrecto.

#### Caso AC3-007 · Redirección con varios roles

- **Salud:** 100.
- **Resultado:** PASSED en 53 commits, desde `283a6c6`.
- **Veredicto:** Sano.
- **Por qué:**
  - Tres ingresos de usuarios con dos o tres roles van a `/solicitar/` por la puerta del solicitante, y la raíz `/` los lleva a `/configuracion/bloques/`, `/validador/` y `/apoyo/`.
  - Las consultas bajan de 45 a 42 en `0ee34aa` (tres ingresos válidos).
  - El GET a `/` es de US-08 (C-2), pero es una redirección de costo constante.
- **Observaciones de la prueba:** la prioridad de la raíz es la regla de ADR-G-10 (US-08 AC5), y la Nota ya lo dice.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

### AC4: Mensaje de error genérico

#### Caso AC4-001 · Contraseña incorrecta con correo registrado

- **Salud:** 100.
- **Resultado:** FAILED de `283a6c6` a `23d383d` (8 commits) con el aviso anterior (`'Correo o con... incorrectos.'`); PASSED en 45 commits desde `b7b9a84`.
- **Veredicto:** Defecto real (R-1).
- **Por qué:**
  - El caso pasa y el mensaje es genérico.
  - Su único intento fallido hace 5 consultas con 1 duplicada (el CSV de `de79529` y E1), y la duplicada es la segunda lectura de `Parametros` de R-1.
  - El tramo FAILED es el cambio de literal de `b7b9a84` («un solo aviso»).
- **Observaciones de la prueba:** `MENSAJE_GENERICO` es un literal del módulo de pruebas, no una constante del código, como pide qa-1 (8.4).
- **Qué hacer:** A.1 (R-1, Baja): actualizar la Observación QA (sección 5): `de79529` en lugar de `d9c19fc`, y 5 consultas en lugar de 7.
- **¿Se descarta con certeza?:** no es un falso positivo: el costo evitable se ve en el código (líneas 55 y 72) y en E1.

#### Caso AC4-002 · La contraseña distingue mayúsculas

- **Salud:** 100.
- **Resultado:** FAILED de `283a6c6` a `23d383d` con la variante `clavemixta2026`; PASSED en 45 commits desde `b7b9a84`.
- **Veredicto:** Sano.
- **Por qué:**
  - Las tres variantes de capitalización hacen 15 consultas, 5 por intento y 1 duplicada cada uno.
  - El conteo es plano en los 45 commits: la lectura extra de R-1 entró en su primer commit PASSED.
  - El tramo FAILED es el aviso anterior a `b7b9a84`.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC4-003 · Correo no registrado

- **Salud:** 100.
- **Resultado:** FAILED de `283a6c6` a `23d383d`; PASSED en 45 commits desde `b7b9a84`.
- **Veredicto:** Sano.
- **Por qué:**
  - Dos intentos con correos inexistentes hacen 6 lecturas y 0 escrituras: no hay cuenta a la que sumarle el fallo, y `_con_error` lee `Parametros` una sola vez.
  - Comprueba que el usuario existente no recibe el fallo (`intentos_fallidos == 0`).
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC4-004 · Sin enumeración de usuarios

- **Salud:** 100.
- **Resultado:** FAILED de `283a6c6` a `23d383d`; PASSED en 45 commits desde `b7b9a84`.
- **Veredicto:** Sano.
- **Por qué:**
  - Compara el HTML completo de un fallo con una cuenta registrada y de uno con una inexistente, y son iguales.
  - Las 8 consultas (7 lecturas, 1 escritura) muestran la diferencia de costo entre los dos casos: la cuenta existente guarda el contador. Es el canal de tiempo de ADR-01-06, fuera de las pruebas.
- **Observaciones de la prueba:** la aserción sobre `personas/_formulario_ingreso.html` fija el nombre de la plantilla, no el criterio.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC4-005 · Campos vacíos o incompletos

- **Salud:** 100 (`memoria_peak_mb` 98 y `memoria_final_mb` 99, que redondean a 100).
- **Resultado:** FAILED de `283a6c6` a `23d383d` con `{'username': '', 'password': ''}`; PASSED en 45 commits desde `b7b9a84`.
- **Veredicto:** Sano.
- **Por qué:** las tres combinaciones vacías hacen 10 consultas. La memoria está 9,5 KB sobre el objetivo, y 5,6 KB de eso es `9d2b77c` (C-1).
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** nada propio (C-1 en la sección 4).
- **¿Se descarta con certeza?:** sí.

#### Caso AC4-006 · Correo con formato inválido

- **Salud:** 100.
- **Resultado:** FAILED de `283a6c6` a `23d383d` con `usuario-sin-arroba`; PASSED en 45 commits desde `b7b9a84`.
- **Veredicto:** Sano.
- **Por qué:** los correos mal formados hacen 15 lecturas y 0 escrituras, porque ninguno corresponde a una cuenta. El mensaje es el genérico en todos. Plano en los 45 commits.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC4-007 · Cuenta desactivada o sin rol Solicitante

- **Salud:** 100.
- **Resultado:** FAILED de `283a6c6` a `23d383d`; PASSED en 45 commits desde `b7b9a84`.
- **Veredicto:** Sano.
- **Por qué:**
  - `2aa7fc9` (#51, US-08) suma una lectura al guardar la cuenta inactiva (E5: de 5 a 6 consultas), y `0ee34aa` resta 2. El caso queda en 17 consultas y la mediana ya absorbe el salto.
  - Da 100 sin las etiquetas de su Nota heredada, que tampoco están en el campo 8.
  - E5 muestra que la cuenta inactiva con la clave correcta suma un intento fallido (`UPDATE personas_usuario`). El caso no lo afirma ni lo niega para el usuario A, y eso depende de ADR-G-17.
- **Observaciones de la prueba:** comprueba `intentos_fallidos == 0` en B y C, pero no en A.
- **Qué hacer:**
  - A.4: quitar la Nota `Ajuste de salud:`. La métrica da 100 sin ajuste, y su texto sobre los SAVEPOINT ya no corresponde.
  - A.5: agregar la Nota «Depende de ADR-G-17.» y, cuando se decida, la aserción del contador del usuario A.
- **¿Se descarta con certeza?:** sí para la salud y el mensaje. El contador de la cuenta inactiva queda pendiente de ADR-G-17.

#### Caso AC4-008 · Entradas maliciosas

- **Salud:** 99. Bajo 100: `memoria_peak_mb` 94 (565,3 frente a 548,4 KB) y `memoria_final_mb` 92 (541,4 frente a 523,3 KB).
- **Resultado:** PASSED en 53 commits, desde `283a6c6`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:**
  - Envía 10 cargas de inyección. `b7b9a84` le suma 10 consultas, de 30 a 40, ya absorbidas por la mediana: la lectura de `Parametros` del aviso en cada fallo. En los 5 fallos con la cuenta existente esa lectura se repite (R-1, 5 duplicadas).
  - La memoria está 16,8 y 18,1 KB sobre el objetivo. De eso, 7,1 y 7,0 KB son `9d2b77c` (C-1), y el resto son saltos ajenos menores que la tolerancia: `73fdaab` +5,4, `2aa7fc9` +3,2 y +4,9, y `758fc2d` +5,7 KB.
  - Sin C-1 queda en 99.
- **Observaciones de la prueba:**
  - Las 5 cargas sobre la contraseña son fallos de la cuenta existente, que suma intentos. Por eso comprueba que la cuenta siga existiendo y no su estado. La Nota ya menciona ese bloqueo colateral.
  - Las lecturas de `Usuario.objects` están en la Verificación, como corresponde.
- **Qué hacer:** nada propio. C-1 (A.2) se aplica desde la sección 4. El resto no se ajusta: no hay saltos sobre la tolerancia, así que N = 0.
- **¿Se descarta con certeza?:** sí para C-1 (E3). El resto son saltos de 1,5 a 5,7 KB de commits ajenos que no se pueden atribuir uno por uno.

#### Caso AC4-009 · Reintento exitoso tras un fallo

- **Salud:** 100.
- **Resultado:** FAILED de `283a6c6` a `23d383d`; PASSED en 45 commits desde `b7b9a84`.
- **Veredicto:** Sano.
- **Por qué:** un fallo y un ingreso válido hacen 17 consultas tras `0ee34aa` (antes 18). Lee la sesión entre los dos en la Ejecución, porque el ingreso siguiente la crea; la Nota lo explica. Comprueba que el contador vuelve a 0.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

### AC5: Bloqueo temporal de la cuenta

#### Caso AC5-001 · Bloqueo al quinto fallo

- **Salud:** 99. Bajo 100: `memoria_peak_mb` 98 y `memoria_final_mb` 96 (385,6 frente a 373,3 KB).
- **Resultado:** FAILED de `283a6c6` a `23d383d` con `assert False` (la cuenta no se bloqueaba); PASSED en 45 commits desde `b7b9a84`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:**
  - Comprueba el bloqueo exacto: `bloqueado_hasta == t0 + 15 minutos` con el reloj fijo.
  - La memoria final está 12,3 KB sobre el objetivo, y 5,6 KB de eso es `9d2b77c` (C-1). Sin C-1 llega a 100.
  - Las consultas bajan de 29 a 28 en `0ee34aa`.
- **Observaciones de la prueba:** el estado tras el quinto fallo se lee en la Ejecución, antes del sexto intento; la Nota lo explica.
- **Qué hacer:** nada propio (C-1, A.2, en la sección 4).
- **¿Se descarta con certeza?:** sí: el escenario sin C-1 da 100 (M1 con E3).

#### Caso AC5-002 · Cuatro fallos no bloquean

- **Salud:** 99. Bajo 100: `memoria_peak_mb` 97 y `memoria_final_mb` 93 (201,3 frente a 189,9 KB).
- **Resultado:** PASSED en 53 commits, desde `283a6c6`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:**
  - `b7b9a84` suma 4 consultas (R-1, un fallo cada una) y `0ee34aa` resta 1, de 25 a 28 en total. La mediana absorbe las dos cosas.
  - La memoria final está 11,4 KB sobre el objetivo, y 3,8 KB son de `9d2b77c`. Sin C-1 llega a 100.
- **Observaciones de la prueba:** el estado tras el cuarto fallo se lee en la Ejecución porque el ingreso siguiente reinicia el contador; la Nota lo explica.
- **Qué hacer:** nada propio (C-1).
- **¿Se descarta con certeza?:** sí.

#### Caso AC5-003 · Credenciales correctas durante el bloqueo

- **Salud:** 100.
- **Resultado:** FAILED de `283a6c6` a `23d383d` con el aviso de cuenta bloqueada anterior; PASSED en 45 commits desde `b7b9a84`.
- **Veredicto:** Sano.
- **Por qué:** con la cuenta ya bloqueada en el Setup, el ingreso con la clave correcta hace 2 lecturas y ninguna escritura (1 menos desde `0ee34aa`). Responde el aviso genérico y no abre sesión.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC5-004 · Los intentos durante el bloqueo no extienden el plazo

- **Salud:** 100.
- **Resultado:** FAILED de `283a6c6` a `23d383d` con `assert False`; PASSED en 45 commits desde `b7b9a84`.
- **Veredicto:** Sano.
- **Por qué:**
  - Tres intentos sobre una cuenta bloqueada hacen 8 lecturas y 0 escrituras: el plazo no se toca.
  - Comprueba que `bloqueado_hasta` es el original y que el contador no cambia.
  - `0ee34aa` resta una consulta.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC5-005 · Vencimiento del bloqueo

- **Salud:** 100.
- **Resultado:** FAILED de `283a6c6` a `23d383d` con el aviso de bloqueo anterior; PASSED en 45 commits desde `b7b9a84`.
- **Veredicto:** Sano.
- **Por qué:**
  - Con el reloj fijo prueba los dos lados de la frontera (`minutos_bloqueo` − 1 s y + 1 s).
  - Las consultas bajan de 16 a 14 en `0ee34aa`.
  - El final de memoria es bajo (80 KB) y plano.
- **Observaciones de la prueba:** la sesión antes del vencimiento se lee en la Ejecución, y la Nota lo explica.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC5-006 · El contador se reinicia tras un ingreso exitoso

- **Salud:** 98. Bajo 100: `memoria_peak_mb` 96 y `memoria_final_mb` 82 (243,9 frente a 225,7 KB).
- **Resultado:** PASSED en 53 commits, desde `283a6c6`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:**
  - Es el test con más fallos por cliente: 7 fallos, 2 ingresos y 1 cierre. `b7b9a84` le suma 7 consultas (R-1) y `0ee34aa` le resta 2, y queda en 56.
  - La memoria final está 18,2 KB sobre el objetivo:
    - `2aa7fc9` (#51, US-08), +10,8 KB, es el único salto sobre la tolerancia y es el escalón ⤴. E6 lo reproduce con +4,9 KB.
    - `9d2b77c` aporta +4,3 KB (C-1).
    - `758fc2d` (#69, US-04) aporta +5,1 KB.
  - Sin C-1 queda en 99.
- **Observaciones de la prueba:** los tres estados intermedios se leen en la Ejecución, y la Nota lo explica.
- **Qué hacer:**
  - A.4: agregar a la Nota un «Costo explicado:» del salto de `2aa7fc9` en `memoria_final_mb`, sin etiqueta. La parte ajena sobre la tolerancia daría N = 60 (10,8 de 18,2 KB), pero E6 reproduce solo 4,9 KB, así que no hay certeza para ajustar.
  - C-1 se aplica desde la sección 4.
- **¿Se descarta con certeza?:** no del todo: el commit es ajeno, pero el tamaño del salto no se confirmó fuera del CSV.

#### Caso AC5-007 · El bloqueo es por cuenta

- **Salud:** 100.
- **Resultado:** PASSED en 53 commits, desde `283a6c6`.
- **Veredicto:** Sano.
- **Por qué:** bloquea a A con 5 fallos y B entra desde el mismo cliente. `b7b9a84` le sumó 5 consultas (R-1) y `0ee34aa` le restó 1, y queda en 31 con 5 duplicadas. La mediana ya lo absorbió.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC5-008 · El bloqueo persiste entre sesiones

- **Salud:** 99. Bajo 100: `memoria_peak_mb` 98 y `memoria_final_mb` 94 (196,5 frente a 185,7 KB).
- **Resultado:** FAILED de `283a6c6` a `23d383d` con el aviso de bloqueo anterior; PASSED en 45 commits desde `b7b9a84`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:**
  - Usa dos clientes (dos «navegadores»), así que construye dos cadenas de middleware en la Ejecución. En `9d2b77c` sube +11,4 KB de pico y +9,6 KB de final, más que cualquier otro test de un solo cliente, y es el único salto sobre la tolerancia.
  - Sin C-1 llega a 100.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** nada propio. Con C-1 (A.2) se precargan los dos clientes. No lleva ajuste, aunque el salto de `9d2b77c` supera la tolerancia: lo corrige A.2.
- **¿Se descarta con certeza?:** sí: E3 da 4,7 KB por cliente nuevo y aquí hay dos.

#### Caso AC5-009 · El bloqueo no se evade con variantes del correo

- **Salud:** 100.
- **Resultado:** FAILED de `283a6c6` a `d9c19fc` (49 commits) con «Las variantes del correo con espacios no cuentan…»; PASSED en 4 commits desde `0ee34aa`.
- **Veredicto:** Sano.
- **Por qué:**
  - `0ee34aa` toma el correo de `cleaned_data` y busca la cuenta con `email__iexact`, así que las variantes cuentan y bloquean.
  - E4 lo confirma con espacios, tabulador, NBSP, mayúsculas y salto de línea, y con el usuario bloqueado que intenta entrar con `' bloqueado@uach.cl'`.
  - Su 100 sale de 4 commits (C-4).
- **Observaciones de la prueba:** las aserciones tienen mensaje y separan los dos lados del defecto (contar y entrar).
- **Qué hacer:** A.1: quitar la Etiqueta QA (Crítica) y la Observación QA. El defecto D-1 ya no está.
- **¿Se descarta con certeza?:** sí: la corrección está en el código y E4 la reproduce fuera de pytest.

#### Caso AC5-010 · Sin filtración tras varios fallos

- **Salud:** 99. Bajo 100: `memoria_peak_mb` 95 (648,5 frente a 632,9 KB) y `memoria_final_mb` 96.
- **Resultado:** FAILED de `283a6c6` a `23d383d` con `assert False`; PASSED en 45 commits desde `b7b9a84`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:**
  - Envía 12 fallos, 6 con una cuenta existente y 6 con una inexistente, y compara el HTML desde el quinto. Hace 46 consultas, planas en la ventana.
  - El pico está 15,6 KB sobre el objetivo, y 8,1 KB de eso es `9d2b77c`, justo bajo la tolerancia. Sin C-1 llega a 100.
- **Observaciones de la prueba:** la diferencia de consultas entre la cuenta existente y la inexistente es el canal de ADR-01-06, fuera de las pruebas.
- **Qué hacer:** nada propio (C-1).
- **¿Se descarta con certeza?:** sí.

#### Caso AC5-011 · Parámetros de seguridad configurables

- **Salud:** 100 (`memoria_final_mb` 99, que redondea a 100).
- **Resultado:** FAILED de `283a6c6` a `23d383d`; PASSED en 45 commits desde `b7b9a84`.
- **Veredicto:** Sano.
- **Por qué:**
  - Con `intentos_maximos=3` y `minutos_bloqueo=7` comprueba el mensaje con esas cifras y el vencimiento a los 7 minutos.
  - Las consultas bajan de 32 a 30 en `0ee34aa`.
  - La memoria final está 8,8 KB sobre el objetivo, y 4,3 KB son de `9d2b77c`.
- **Observaciones de la prueba:** el estado tras el tercer fallo y la sesión durante el bloqueo se leen en la Ejecución, y la Nota lo explica.
- **Qué hacer:** nada propio (C-1).
- **¿Se descarta con certeza?:** sí.

### AC6: Solicitud de cambio de contraseña

#### Caso AC6-001 · Enlace a la recuperación

- **Salud:** 100 (`sin_db`).
- **Resultado:** PASSED en 53 commits, desde `283a6c6`.
- **Veredicto:** Sano.
- **Por qué:** un GET a la puerta comprueba el enlace a `/clave/`. Memoria de 155 KB, plana.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC6-002 · Formulario de solicitud de clave

- **Salud:** 100 (`sin_db`).
- **Resultado:** FAILED de `435667d` a `945a7bd` (el enlace «volver» apuntaba a `/login/`); PASSED en 53 commits desde `283a6c6`.
- **Veredicto:** Sano.
- **Por qué:**
  - Comprueba el título, el CSRF, la etiqueta y el campo `email`, y el enlace de vuelta a `/solicitante/entrar/`.
  - Del botón solo pide texto no vacío (ADR-G-14), porque el literal de hoy corresponde al enlace que ADR-01-01 reemplaza.
  - Memoria de 177 KB, plana.
- **Observaciones de la prueba:** el oráculo neutralizado del botón es deliberado y está en la Nota.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC6-003 · Solicitud con un correo registrado

- **Salud:** 0 (sin PASSED; con la etiqueta propuesta, S/IMPL).
- **Resultado:** SKIPPED en 57 commits, desde `435667d` («Pendiente de implementación»), sin ningún FAILED. Antes, anacronismo.
- **Veredicto:** No implementado.
- **Por qué:** el código de 6 dígitos que este caso espera en el correo no existe: hoy se envía un enlace con token (ADR-01-01). El Setup está implementado y el `skip` está en la Ejecución.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** `sin_implementacion`.
- **¿Se descarta con certeza?:** sí: 57 commits en `skip` y 0 FAILED.

#### Caso AC6-004 · Solicitud con un correo no registrado

- **Salud:** 100.
- **Resultado:** PASSED en 57 commits, desde `435667d` (#11).
- **Veredicto:** Sano.
- **Por qué:**
  - El POST con un correo desconocido redirige a `/clave/enviada/`, la confirmación es neutra y no sale ningún correo.
  - Una lectura en toda la serie.
  - Es el único caso de AC6 que no depende del código de AC7.
- **Observaciones de la prueba:** sigue el `Location` de la respuesta dentro de la Ejecución. Es la segunda petición del flujo, no una comprobación.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC6-005 · Correo vacío o inválido en la recuperación

- **Salud:** 99 (`sin_db`). Bajo 100: `memoria_peak_mb` 99 y `memoria_final_mb` 97 (378,8 frente a 367,8 KB).
- **Resultado:** PASSED en 57 commits, desde `435667d`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:**
  - Las cinco entradas inválidas responden `200` con error en `email` y no envían correo.
  - La memoria final está 11,1 KB sobre el objetivo. El escalón ⤴ es `09db5d1` (#34, agenda y flotantes, +11,6 KB), pero la mediana ya lo absorbió, y 7,0 KB del exceso de hoy son `9d2b77c`.
  - Sin C-1 llega a 100.
- **Observaciones de la prueba:** el oráculo lee `response.context["form"].errors` y no el mensaje que ve el usuario. Cumple el criterio («rechaza sin emitir avisos ni fallar»), pero depende de que la vista use un formulario de Django.
- **Qué hacer:** nada propio (C-1).
- **¿Se descarta con certeza?:** sí.

#### Caso AC6-006 · Flujo completo de restablecimiento

- **Salud:** 0 (con la etiqueta propuesta, S/IMPL).
- **Resultado:** SKIPPED en 57 commits, desde `435667d`, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** el pedido del código y el cambio con él van en el Setup, y la Ejecución prueba el ingreso con la clave nueva. Sin el código de AC7 no hay flujo que ejecutar.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** `sin_implementacion`.
- **¿Se descarta con certeza?:** sí.

#### Caso AC6-007 · Validación de la nueva contraseña

- **Salud:** 0 (con la etiqueta propuesta, S/IMPL).
- **Resultado:** SKIPPED en 57 commits, desde `435667d`, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** la confirmación que no coincide se envía en el formulario del código, que no existe. La vigencia y el uso único que antes probaba pasaron a AC7-003 y AC7-004.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** `sin_implementacion`.
- **¿Se descarta con certeza?:** sí.

#### Caso AC6-008 · Recuperación de cuentas bloqueadas o desactivadas

- **Salud:** 0 (con la etiqueta propuesta, S/IMPL).
- **Resultado:** SKIPPED en 57 commits, desde `435667d`, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** espera el pedido del código para una cuenta con bloqueo vigente y para una dada de baja, y ese pedido no existe en `main`. El Setup ya carga `Parametros` y crea las dos cuentas.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** `sin_implementacion`.
- **¿Se descarta con certeza?:** sí.

### AC7: Código de 6 dígitos de un solo uso

#### Caso AC7-001 · Cambio con un código vigente

- **Salud:** 0 (con la etiqueta propuesta, S/IMPL).
- **Resultado:** SKIPPED en 57 commits, desde `435667d`, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** es el flujo principal del código de 6 dígitos. `main` solo tiene el enlace con token de AC6.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** `sin_implementacion`.
- **¿Se descarta con certeza?:** sí.

#### Caso AC7-002 · Formato del código

- **Salud:** 0 (con la etiqueta propuesta, S/IMPL).
- **Resultado:** SKIPPED en 57 commits, desde `435667d`, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** pide 100 códigos para que alguno empiece con cero (1 − 0,9¹⁰⁰ ≈ 99,997 %). Sin generador de códigos no hay nada que medir.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** `sin_implementacion`.
- **¿Se descarta con certeza?:** sí.

#### Caso AC7-003 · Vencimiento a los 10 minutos

- **Salud:** 0 (con la etiqueta propuesta, S/IMPL).
- **Resultado:** SKIPPED en 57 commits, desde `435667d`, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** adelanta el reloj con `mock.patch` a los 10 minutos exactos, como AC5-005, sobre un código que no se emite.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** `sin_implementacion`.
- **¿Se descarta con certeza?:** sí.

#### Caso AC7-004 · Código de un solo uso

- **Salud:** 0 (con la etiqueta propuesta, S/IMPL).
- **Resultado:** SKIPPED en 57 commits, desde `435667d`, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** el primer uso del código va en el Setup y la Ejecución intenta el segundo. No hay código que usar.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** `sin_implementacion`.
- **¿Se descarta con certeza?:** sí.

#### Caso AC7-005 · Un código nuevo anula el anterior

- **Salud:** 0 (con la etiqueta propuesta, S/IMPL).
- **Resultado:** SKIPPED en 57 commits, desde `435667d`, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** necesita dos pedidos de código seguidos para la misma cuenta, y el pedido no existe.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** `sin_implementacion`.
- **¿Se descarta con certeza?:** sí.

#### Caso AC7-006 · Código incorrecto o mal formado

- **Salud:** 0 (con la etiqueta propuesta, S/IMPL).
- **Resultado:** SKIPPED en 57 commits, desde `435667d`, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** envía variantes vacías, con letras y de 5 y 7 dígitos a un formulario de código que `main` no tiene.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** `sin_implementacion`.
- **¿Se descarta con certeza?:** sí.

#### Caso AC7-007 · Código ligado a su cuenta

- **Salud:** 0 (con la etiqueta propuesta, S/IMPL).
- **Resultado:** SKIPPED en 57 commits, desde `435667d`, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** intenta usar el código de una cuenta para cambiar la clave de otra. La Nota deja abierto cómo identifica la cuenta el formulario, que aún no existe.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** `sin_implementacion`.
- **¿Se descarta con certeza?:** sí.

#### Caso AC7-008 · Intentos fallidos sobre el código

- **Salud:** 0 (con la etiqueta propuesta, S/IMPL).
- **Resultado:** SKIPPED en 57 commits, desde `435667d`, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** anula el código tras 5 intentos incorrectos (el umbral de AC5, ADR-01-02). Sin el código no hay intentos que contar.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** `sin_implementacion`.
- **¿Se descarta con certeza?:** sí.

---

## 7. Salud global recalculada

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (sin correcciones) | 51 | 76 |
| Reproducción M1 | 51 | 75,86 → 76 (igual que la herramienta, test por test) |
| Previsión tras el consumo: `sin_implementacion` en AC6-003, AC6-006 a AC6-008 y AC7-001 a AC7-008, y el ajuste nuevo de AC3-002 | 39 | 99,72 → 100 |
| Además, sin C-1 (la cadena de middleware fuera de la Ejecución, E3) | 39 | 99,87 → 100 |

Solo con `sin_implementacion`, sin el ajuste, la global sería 99,21 → 99. C-2 ya está descontado en la previsión por el ajuste de AC3-002. C-3, C-4 y C-5 no cambian puntajes.

| Test | Salud | Causa restante |
| --- | --- | --- |
| AC3-002 | 97 | Lo que el tope de 90 deja en las consultas y en el pico, y el 80 de `memoria_final_mb`: el código de `/solicitar/` de otras historias (C-2) |
| AC4-008 | 99 | Saltos ajenos de memoria menores que la tolerancia (`73fdaab`, `2aa7fc9` y `758fc2d`) |
| AC5-006 | 99 | El salto de `2aa7fc9` en `memoria_final_mb` (+10,8 KB en el CSV y +4,9 KB en E6), sin certeza para ajustarlo |

**Lo que esto dice de la herramienta.**

- B (P-1): el salto global de `9d2b77c` tiene una causa concreta. Cada `Client` nuevo construye su cadena de middleware en la primera petición, y el precalentamiento del `conftest.py` no lo cubre (E3: +4,7 KB de pico y +4,6 KB de final, solo con el cliente nuevo). Se corrige en las pruebas (C-1, A.2). El test de control de P-1 lo vería solo si hace una petición con un `Client` nuevo.
- B (P-1): `561bba1` y `d7a12ff` suben +1,88 MB la memoria de 33 tests y `72ac1e6` la devuelve. Ni E1 ni E3 lo reproducen. Es un salto global sin causa en el código de US-01, que el test de control debería detectar (C-3).
- B (P-2): en US-01, las 706 filas copiadas difieren de las reales del mismo código en 3,0 KB como máximo, y en 0,33 KB de mediana (M4). Sobre código idéntico, una sola medición por commit alcanza, y el piso de 8 KB queda holgado.
- B (nuevo, mínimo especial): en `memoria_final_mb` de AC3-002, el objetivo es el mínimo especial que fijó la bajada de `f6ba198` (#19, US-02, de 494 a 318 KB), 50 commits atrás. Con eso la métrica queda en 0 aunque todas las subidas posteriores son ajenas. El mínimo especial no distingue una bajada de otra historia de una mejora propia, y no deja de regir cuando una subida persistente posterior (⤴) lo supera. Propuesta para evaluar: que el mínimo especial caduque cuando un escalón ⤴ posterior lo supera, y volver a la mediana desde ahí.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Destino | Prioridad |
| --- | --- | --- | --- | --- | --- |
| 1 | Agregar `sin_implementacion` al campo 8 de los 12 casos en `skip` | `us-01-inicio-de-sesion.md`: AC6-003, AC6-006, AC6-007, AC6-008 y AC7-001 a AC7-008 | La salud global de 76 a 99 | `sin_implementacion` | Alta |
| 2 | Quitar la Etiqueta y la Observación QA de los defectos corregidos en `0ee34aa` | `.md`: AC5-009 (Crítica), AC2-004 (Media), AC1-003 (Media) | C-5; D-1, D-2 y D-3 ya no están | A.1 | Alta (las etiquetas que se quitan son una Crítica y dos Media) |
| 3 | Reescribir la Nota de ajuste y agregar `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_80` | `.md`: AC3-002 | C-2; AC3-002 de 77 a 97 | A.4 | Media |
| 4 | Crear el cliente con `cliente()` en el Setup de los 51 casos | `.md` y `.py` de US-01 | C-1; la memoria de 7 tests y el escalón de `9d2b77c` | A.2 | Media |
| 5 | Decidir ADR-01-05 y fijar el literal de la puerta con sesión; agregar la Nota «Depende de ADR-01-05.» | `docs/adr/adr-us-01-inicio-de-sesion.md`; `.md` y `.py`: AC3-006 | El posible falso positivo de AC3-006 | A.5, después A.2 | Media |
| 6 | Actualizar ADR-01-03 (registrar la opción 1, aplicada en `0ee34aa`) y ADR-01-04 (el formulario ya declara `method`; sin htmx el ingreso responde `204` sin `Location`) | `docs/adr/adr-us-01-inicio-de-sesion.md` | C-5; contextos con «hoy falla» | A.5 | Media |
| 7 | Actualizar la Observación QA de R-1: `de79529` y 5 consultas | `.md`: AC4-001 | R-1 | A.1 | Baja |
| 8 | Cargar `Parametros` una sola vez por intento fallido en `entrar` | `src/personas/views.py` (desarrolladores, vía la Observación de AC4-001) | R-1 | A.1 | Baja |
| 9 | Agregar `Parametros.cargar()` al Setup y fijar la fecha con `mock.patch` | `.md` y `.py`: AC3-002 | C-2: escritura constante en la Ejecución y dependencia de la fecha (E8) | A.2 | Baja |
| 10 | Quitar la Nota de ajuste de AC4-007 y agregar «Depende de ADR-G-17.» | `.md`: AC4-007 | C-5; ADR-G-17 sigue Propuesto | A.4 y A.5 | Baja |
| 11 | Agregar «Costo explicado:» del salto de `2aa7fc9` en `memoria_final_mb`, sin etiqueta | `.md`: AC5-006 | La salud de 98 explicada | A.4 | Baja |
| 12 | Mover `_extraer_estructura(puerta_b…)` a la Verificación | `.md` y `.py`: AC3-006 | Una extracción fuera de su fase | A.2 | Baja |
| 13 | Agregar la evidencia de C-1, C-3 y M4 a P-1 y P-2, y el punto nuevo del mínimo especial | `../qa-metricas/docs/pendientes-calculo-de-salud.md` | Sección 7, «Lo que esto dice de la herramienta» | B | Baja |

---

## 9. Referencias

**Ciclo QA.**

- `docs/tests/qa-1-escribir-casos-de-prueba.md`: 6.3 (elección de los casos), 7.2 (guiones y fases), 7.3 (oráculos), 8.4 (oráculos en el código), 8.5 (pensar en el historial) y 8.6 (casos sin implementar o que fallan).
- `docs/tests/qa-2-medir-y-generar-el-informe.md`: 2.2 (el informe sin correcciones) y 5.5 (patrones que este informe no usa).
- `docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`: 6 (método), 7 (falsos positivos conocidos), 8 (test sin ninguna PASSED), 9 (reproducir antes de afirmar), 10 (veredictos y destinos) y 11 (estructura).
- `docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`: aplica los destinos de este informe.
- `docs/tests/qa-5-trabajo-entre-ciclos.md`: 5.1 (prioridades), 5.3 (los cuatro guiones de la Observación QA) y 5.4 (Notas: `Ajuste de salud:`, `Costo explicado:` y `Depende de ADR-XX-NN.`).

**ADR.**

- `docs/adr/adr-us-01-inicio-de-sesion.md`: ADR-01-01 (código de 6 dígitos en lugar del enlace), ADR-01-02 (umbral de intentos del código), ADR-01-03 (ruta `/login/`), ADR-01-04 (ingreso sin JavaScript), ADR-01-05 (puerta con sesión abierta) y ADR-01-06 (tiempo de respuesta como canal).
- `docs/adr/adr-general.md`: ADR-G-10 (puertas y roles), ADR-G-14 (literales de AC7) y ADR-G-17 (intentos de una cuenta desactivada).

**Commits de `main` citados.**

| Commit | PR | Qué es |
| --- | --- | --- |
| `e940d8f` | — | Inicio del repositorio |
| `435667d` | #11 | US-08, puertas por rol |
| `945a7bd` | #15 | Solicitudes alineadas con `main` |
| `283a6c6` | #16 | Puerta del solicitante |
| `f6ba198` | #19 | US-02, solicitud de reserva |
| `dc057b4` | #23 | US-17, restringir bloques |
| `23d383d` | #24 | US-14, bloques del personal de apoyo |
| `b7b9a84` | #25 | US-01, un solo aviso al fallar y correo sin mayúsculas |
| `78208b6` | #27 | US-09, historial de solicitudes |
| `124ae67` | #28 | US-07, validación |
| `73fdaab` | #29 | US-03, confirmar asistencia |
| `09db5d1` | #34 | Agenda y flotantes |
| `2865189` | #42 | US-10, historial de sanciones |
| `8d11c4c` | #43 | Jornada por semana |
| `da01bef` | #44 | US-03, recordatorio |
| `29a9106` | #45 | US-05, áreas |
| `48375c8` | #46 | Usabilidad del recorrido |
| `e61af05` | #49 | Identidad visual |
| `72ac1e6` | #50 | US-20, formulario de check-out |
| `2aa7fc9` | #51 | US-08, usuarios |
| `561bba1` | #53 | US-12, historial de sanciones del administrador |
| `d7a12ff` | #54 | US-02, publicar solicitantes |
| `725d165` | #56 | Limpieza del repositorio |
| `9d2b77c` | #57 | Producción (WhiteNoise) |
| `7770bef` | #65 | Bloques por área |
| `d9c19fc` | #66 | Casos de prueba (ciclo anterior) |
| `0ee34aa` | #67 | US-01, defectos de la auditoría QA del ingreso |
| `5f55e1f` | #68 | US-02, defectos de la auditoría QA de la solicitud |
| `758fc2d` | #69 | US-04, marcas de tope |
| `de79529` | #70 | Diagramas al día (último commit medido) |

**Herramienta.**

- `../qa-metricas/src/domain.js`: `toleranciaRuido`, `minimoEspecialDe`, `limiteCeroDe`, `puntajeEvolutivo`, `escalonPersistenteDe` y los ajustes `sum`/`res`.
- `../qa-metricas/config.json`: `PISO`, `TOLERANCIA_MIN`, `ESCALA_RELATIVA` y `MIN_ESPECIAL_PERSISTENCIA`.
- `../qa-metricas/docs/pendientes-calculo-de-salud.md`: P-1 y P-2.
