> **Plantilla de los informes de conclusiones.** Es el informe de conclusiones de US-01 en `d9c19fc` en su forma original, tal como quedó en el commit `8ea58f7`, antes de que sus defectos, decisiones y ajustes se movieran a los casos, a los ADR y a la herramienta QA. Se conserva como plantilla y referencia de método: estructura, nivel de detalle y criterios. Sus cifras y conclusiones son de US-01 en ese momento, y sus referencias al protocolo QA son de un documento que ya no existe: se dividió en los cinco documentos del ciclo QA (`docs/tests/qa-1` a `qa-5`). La estructura obligatoria de un informe de conclusiones está en `docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, sección 11.

# Conclusiones del cruce: informe US-01 (d9c19fc) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-19 |
| Rama | `fix/casos-prueba` (sobre `main` en `d9c19fc`) |
| Informe analizado | `docs/tests/informe_us-01_d9c19fc.md` (51 tests, 62 commits, salud global 56/100, 0 omitidos) |
| Datos crudos | `docs/tests/1-us-01.csv` (13 082 líneas, 20 columnas) |
| Casos documentados | `docs/tests/us-01-inicio-de-sesion.md` |
| Implementación de las pruebas | `src/personas/tests/test_inicio_de_sesion.py` |
| Código revisado (solo lectura) | `src/personas/views.py` (`entrar`), `src/personas/models.py` (`Usuario.save`), `src/personas/templates/personas/_formulario_ingreso.html`, `src/oev/urls.py`, `src/oev/settings.py`, `src/conftest.py` |
| Motor de salud revisado | repositorio `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`) |

Este documento es la única salida del análisis. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta. Por eso no usa el formato de los documentos de pruebas: lo que aquí se propone cambiar en esos archivos queda como recomendación.

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-12)
5. Defectos reales (D-1 a D-3) y observación real menor (R-1)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-01? Un **falso positivo de salud** es una métrica baja que no se debe a US-01: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Veredictos usados:

| Veredicto | Significado |
| --- | --- |
| **Sano** | Resultado real y salud real (100 o casi). |
| **Resultado real, salud FP** | El test prueba lo que dice, pero la salud baja por causas ajenas a US-01. |
| **Defecto real** | El test falla y el defecto se confirmó por una segunda vía (protocolo 7.4). |
| **No implementado** | Test en `skip` en todos los commits: la funcionalidad no existe. Su 0 no es un defecto. |
| **Posible FP del resultado** | El test pasa, pero su oráculo es débil o contradice el criterio vigente. |

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n) y cada test las cita. Los códigos R, X, V y FP son los del protocolo QA, sección 7.1.

---

## 2. Resumen

1. **De los 51 tests, 3 fallan por defectos reales, 12 no están implementados y 36 pasan.** Los 3 defectos (AC1-003, AC2-004 y AC5-009) se confirmaron fuera de pytest. El más grave es AC5-009: el bloqueo de AC5 se evita escribiendo el correo con espacios alrededor (D-1, Crítica).
2. **Ninguna de las bajas de salud de los 36 tests que pasan se debe a una regresión del código de US-01.** Todas se explican por cuatro causas metodológicas o ajenas:
   - la tolerancia de memoria, más estrecha que el ruido de la medición (C-1);
   - los conteos de consultas sin tolerancia, con objetivo en el mínimo histórico (C-2);
   - los `SAVEPOINT`/`RELEASE` que agregó US-08 en `2aa7fc9` (C-3);
   - las páginas de otras historias medidas dentro de la fase de Ejecución (C-4).
3. **El 56/100 global no es comparable con el protocolo.** El commit `c7d06e8` de `qa-metricas` dejó de excluir los tests sin ningún PASSED, así que los 12 no implementados cuentan como 0 (C-8). Con la regla del protocolo (excluir los 12 y dejar los 3 defectos en 0) la salud global es **72,6**.
   - Si además se corrigen los dos artefactos demostrables (memoria, y `SAVEPOINT`/`RELEASE` contados como consultas), la salud de los 36 tests que pasan sube de 78,6 a **96,6**.
4. **Solo cuatro tests siguen bajo 100 tras corregir los artefactos:** AC3-001 y AC3-006 (63) y AC3-002 y AC4-007 (75).
   - AC3-001, AC3-006 y AC3-002 bajan porque miden en Ejecución paneles de US-02, US-03, US-05, US-09 y US-10, que crecen con esas historias (X).
   - AC4-007 baja por 1 lectura real que agregó US-08 al fallar el ingreso de una cuenta desactivada (X).
5. **Hay una observación real menor de US-01 (R-1, Baja):** cada intento fallido lee `Parametros` dos veces. No baja la salud porque `consultas_duplicadas` es una métrica absoluta.
6. **Tres tests que pasan tienen riesgo de falso positivo del resultado:**
   - AC6-002 afirma el botón "Enviar enlace", que contradice el texto vigente de AC6 (ADR-01-01: el código reemplaza al enlace).
   - AC3-006 acepta dos resultados opuestos (`200` o `302`).
   - AC1-002 tiene una aserción que no puede fallar.
   - No cambian la salud, pero debilitan lo que el test garantiza.
7. **Riesgo operativo:** el `conftest.py` reescribe el CSV si sus columnas no coinciden con las 19 que conoce, y el CSV tiene hoy 20 (C-10). Una ejecución manual de pytest sin respaldo borra el historial de US-01. En este análisis el CSV se respaldó y se verificó intacto.

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación del motor de salud de `qa-metricas` (`scoreMetric`, `toleranciaRuido`, promedio de 10 métricas, `sin_db`, duplicadas absolutas) sobre el CSV | 50 de 51 tests dan la misma salud que el informe. AC4-009 da 72 y el informe 73 (redondeo). La global da 55,5 y el informe 56 (redondeo). La reimplementación sirve para recalcular escenarios (sección 7). |
| M2 | Serie por commit de cada métrica y commits donde cambia (equivalente a los scripts 13.2 y 13.3 del protocolo) | Saltos de consultas, tiempo y memoria atribuidos a commits concretos (secciones 4 y 6). |
| M3 | Tramos de resultado por commit, con el mensaje de error de cada tramo | Tramo anacrónico identificado (C-7) y fallos persistentes del oráculo en AC1-003, AC2-004 y AC5-009. |
| M4 | Ruido de memoria sobre código idéntico: 613 pares de filas con muestra real y muestra copiada del mismo commit | Mediana 0,51 KB, p90 de 1,0 a 1,5 KB, máximo de 6 a 7 KB; 258 pares exactamente iguales (C-1). |
| M5 | Lectura de las 51 funciones de prueba, de los 51 casos del `.md` y del código de `main` | Observaciones de oráculo, alcance y fase en cada test (sección 6). |
| E1 | Script Django independiente de pytest: un ingreso fallido con la cuenta existente, registrando las consultas | 7 consultas: 2 `SELECT` del usuario, `SELECT` de `Parametros`, `SAVEPOINT`, `UPDATE`, `RELEASE` y otro `SELECT` de `Parametros`. Sin transacción envolvente (E1b y E1c, SQLite) los dos marcadores aparecen como `BEGIN`/`COMMIT`. |
| E2a | Mismo script: 5 fallos con `"  solicitante@uach.cl  "` | `intentos_fallidos` queda en 0 y no hay bloqueo. Luego la clave correcta con los espacios responde `204`. |
| E2b | Cuenta bloqueada con 5 fallos con el correo exacto; ingreso con la clave correcta y un espacio delante del correo | Responde `204` con `HX-Redirect: /solicitar/`: entra durante el bloqueo. |
| E3 | `GET /login/?next=/solicitar/mis-solicitudes/` y, como contraste, `GET /admin/login/?next=/admin/` | El primero responde `301` a `/solicitante/entrar/` sin `next`. El segundo responde `302` a `/soporte/entrar/?next=/admin/`. |
| E4 | Etiqueta `<form>` del formulario de ingreso servido | `<form id="ingreso" hx-post=... hx-target="#ingreso" hx-swap="outerHTML">`, sin `method`. |
| P1 | Suite US-01 ejecutada 3 veces en `d9c19fc` (SQLite en memoria), con respaldo previo del CSV | Las 3 veces: 3 fallan (AC1-003, AC2-004, AC5-009), 36 pasan, 12 se saltan, unos 8 s. Coincide con la última columna del informe. Los CSV se restauraron y `sha256sum -c` dio OK en los 9 archivos. |

Límites del método:

- Las reproducciones E1 a E4 y P1 usan SQLite y la herramienta usa PostgreSQL. Los conteos absolutos pueden diferir en los marcadores de transacción (E1b y E1c). Las conclusiones de resultado no dependen del motor.
- La memoria no se puede reproducir con la precisión que usa la herramienta, porque su propio ruido supera la tolerancia (C-1).

---

## 4. Causas transversales

### C-1. Tolerancia de memoria más estrecha que el ruido (FP)

- **Qué pasa:** `toleranciaRuido` usa para la memoria min(0,1 MB, 2σ), con σ estimada de las diferencias entre commits consecutivos. En US-01 resulta de 0,0005 a 0,004 MB (0,5 a 4 KB), y en algunos tests de 0.
- **Ruido medido (M4):** sobre código idéntico, la memoria varía 0,5 KB de mediana, 1 a 1,5 KB en el p90 y hasta 6 a 7 KB.
- **Una sola muestra:** la memoria se mide en una sola de las 5 repeticiones de cada commit (`QA_MEMORIA=1`), así que cada valor es una muestra única.
- **Resultado:** diferencias de 1 a 9 KB, que están dentro del ruido o son saltos globales del proyecto, llevan `memoria_peak_mb` y `memoria_final_mb` a 0 a 20 puntos.
- **Saltos globales que afectan a muchos tests a la vez** (≥ 2 KB, mediana por test):

| Commit | Qué es | Tests afectados | Salto típico | Clasificación |
| --- | --- | --- | --- | --- |
| `73fdaab` | US-03 confirmar asistencia (PR #29) | 26 | +4,1 KB | X |
| `09db5d1` | agenda y flotantes (PR #34) | 10 | +16,6 KB | X |
| `48375c8` | foco del ingreso en `_formulario_ingreso.html` (PR #46) | 24 | +5,1 KB | V: cambio de US-01 que exige AC1-004 |
| `e61af05` | identidad visual (PR #49) | 11 | +9,2 KB | X |
| `9d2b77c` | producción: whitenoise, `settings.py`, `pytest.ini` (PR #57) | 34 | +4,9 KB | X, global |
| `f6ba198`, `da01bef`, `7770bef` | paneles de US-02, US-03 y bloques por área | 12, 8 y 5 (solo tests que abren paneles) | +6 a +200 KB | X (ver C-4) |

- **Qué hacer:**
  - En la herramienta, poner un piso de tolerancia de memoria no menor a 8 KB (o un 2 % relativo).
  - Medir la memoria en las 5 repeticiones y tomar la mediana.
  - Restar la línea base con un test de control vacío por commit.
- **Para descartar con certeza** que un salto es de US-01, filtrar la instantánea de `tracemalloc` por archivo (`Snapshot.filter_traces` sobre `src/personas/`) y comparar solo esas asignaciones.
- **¿Se descarta con certeza hoy?** Que el salto sea ruido o global, sí: el mismo salto aparece a la vez en decenas de tests, en commits que no tocan US-01. Que no haya además un aumento pequeño propio de US-01 escondido en el ruido, no: con una sola muestra y sin filtro por archivo no se puede afirmar.

### C-2. Conteos sin tolerancia y objetivo en el mínimo histórico (FP)

- **Qué pasa:** los conteos de consultas no tienen `PISO`, así que su tolerancia es 0 y +1 consulta deja la métrica en 0 o cerca (protocolo 7.2).
- **`min_especial`:** cuando, en métricas que no son de tiempo, un valor posterior baja de la mediana más allá de la tolerancia, la herramienta pone el objetivo en ese mínimo. Así, una mejora vieja que otra historia deshizo después penaliza para siempre. Ejemplo: en AC3-001 la bajada de `78208b6` (US-09, −3 consultas) fija el objetivo en 27 aunque el valor estable fue 30.
- **Qué hacer:** dar a los conteos una tolerancia mínima de 1 consulta o del 5 %, y no usar `min_especial` en conteos, o limitarlo a los commits que tocan la historia.
- **¿Se descarta con certeza?** Sí, con la serie (M2): el salto se ubica en un commit y se lee qué toca.

### C-3. `SAVEPOINT` y `RELEASE` de US-08 contados como consultas (X)

- **Qué pasa:** desde `2aa7fc9` (US-08, PR #51, 2026-11-09), `Usuario.save()` corre dentro de `transaction.atomic()` para llamar a `impedir_quedar_sin_administrador`. Dentro de la transacción del test, cada `save` agrega un `SAVEPOINT` y un `RELEASE`, y `src/conftest.py` los cuenta en `consultas_db` (no como lectura ni escritura).
- **Cada ingreso guarda al usuario**, así que suma 2 consultas por cada uno de estos casos:
  - fallo con cuenta existente (`intentos_fallidos += 1`);
  - éxito (reinicio del contador);
  - `last_login` (señal de Django, también con `force_login`).
- **Efecto:** 24 tests suben entre +2 y +22 consultas en ese commit, por ejemplo AC4-001 de 5 a 7 (E1), AC5-005 de 22 a 26 y AC5-006 de 66 a 88.
- **Prueba de que no es costo de US-01:**
  - `consultas_lectura` y `consultas_escritura` no cambian en `2aa7fc9` en ningún test, salvo AC4-007 (+1 lectura, ver su caso).
  - Si `consultas_db` se reemplaza por lectura + escritura y se quita la memoria, 32 de los 36 tests que pasan quedan en 100 (sección 7).
  - Los tests sin `save` en Ejecución (AC4-003, AC4-006, AC5-003, AC5-004) no tienen salto.
- **Qué hacer:** que `conftest.py` excluya de `consultas_db` las sentencias `SAVEPOINT`, `RELEASE SAVEPOINT` y `ROLLBACK TO SAVEPOINT`, o las cuente aparte. Es un falso positivo ya conocido (protocolo 7.2).
- **¿Se descarta con certeza?** Sí.

### C-4. Páginas de otras historias medidas en Ejecución (X)

- **Qué pasa:** AC3-001, AC3-002, AC3-004 y AC3-006 abren en Ejecución el panel `/solicitar/` u otras vistas del solicitante (`/solicitar/mis-solicitudes/`, `/solicitar/mis-sanciones/`).
- **Esas páginas son de US-02, US-03, US-05, US-09 y US-10** y crecen con cada una. Commits con saltos de lectura:
  - `f6ba198` (US-02), `dc057b4` (US-17), `78208b6` (US-09, −3), `2865189` (US-10);
  - `8d11c4c` (jornada), `da01bef` (US-03), `29a9106` (US-05);
  - `d7a12ff` (US-02), `7770bef` (bloques por área).
- **También el tiempo:** en AC3-001 la Ejecución pasa de 0,042 a 0,060 s.
- **Efecto:** el test de US-01 hereda el costo de esas historias. AC3-002 además no pudo pasar antes de `2865189` porque usa `/solicitar/mis-sanciones/`, que crea US-10.
- **Qué hacer:** medir en Ejecución solo el `POST` de ingreso (y el `POST /logout/` en AC3-002), y llevar el `GET` del panel a Verificación. Si se quiere comprobar una vista protegida, usar una sola, estable en todo el historial (`/solicitar/` existe desde `283a6c6`).
- **¿Se descarta con certeza?** Sí, una vez movidos los `GET`. Mientras estén en Ejecución, la salud de esos tests no puede atribuirse a US-01.

### C-5. Muestras copiadas (FP)

- **Qué pasa:** en los commits sin cambios relevantes, el runner ejecuta 2 repeticiones y copia una fila del commit anterior (`mensaje_error` "Muestra copiada de …").
- **Efecto:** como la memoria se mide en una sola repetición, la mediana de esos commits promedia el valor real con el copiado, y aparecen valores intermedios como 0,1985 o 0,3415. No inventan saltos, pero suavizan la serie y bajan la σ, lo que estrecha aún más la tolerancia de C-1.
- **Qué hacer:** excluir las filas copiadas del cálculo de σ y de la mediana de memoria.
- **¿Se descarta con certeza?** Sí: las filas se identifican por el mensaje.

### C-6. Fechas de ejecución, no de commit (FP de trazabilidad)

- **Qué pasa:** las fechas de la tabla de cada test son de la ejecución del runner (casi todas 2026-12-18), no del commit. Por ejemplo, `283a6c6` es del 2026-09-29.
- **Efecto:** no afecta la salud, pero cualquier razonamiento temporal hecho sobre el informe es falso (protocolo 7.2).
- **Qué hacer:** que la herramienta muestre la fecha del commit (`git log -1 --format=%cs`).

### C-7. Tramos anacrónicos y ventanas distintas (FP)

Tramos de resultado (M3):

| Tramo | Resultado | Causa |
| --- | --- | --- |
| `e940d8f` … `47e7649` | ERROR en todos | No existía `oev.settings` o la colección falla |
| `435667d` … `945a7bd` | FAILED casi todos | `NoReverseMatch: login_solicitante`; la ruta llegó en `283a6c6` (PR #16). Excepción: AC6-004 y AC6-005, que usan `/clave/` y pasan desde `435667d` |
| `283a6c6` | Varios FAILED | Formato antiguo del mensaje de error |
| `b7b9a84` en adelante | PASSED | Fix "un solo aviso al fallar el ingreso y correo sin mayúsculas" (#25) |

- **Efecto:** la salud usa solo filas PASSED, así que el tramo no baja la salud. Sí deja ventanas de referencia distintas:
  - 53 commits (AC6-004, AC6-005);
  - 49 (desde `283a6c6`);
  - 41 (desde `b7b9a84`);
  - 38 (AC3-004);
  - 26 (AC3-002);
  - 21 (AC1-004).
  - Un test con ventana corta tiene menos historia para penalizar (protocolo 7.2).
- **Qué hacer:** nada en la prueba; leer el "primer PASSED" como inicio de la ventana.

### C-8. La herramienta ya no excluye los tests sin PASSED (FP de la salud global)

- **Qué pasa:** el commit `c7d06e8` de `qa-metricas` (2026-12-18) quitó la etiqueta `sin_passed` y su exclusión. Desde entonces, un test sin ninguna repetición PASSED entra a la salud global con 0.
- **Contradice el protocolo:**
  - 4.2: "`sin_passed` … Excluye el test de la salud global y del informe".
  - 6.4: "Salud global = promedio de los tests, sin los `sin_passed` ni los Omitido".
  - 7.3: los no implementados "quedan `sin_passed`"; solo los defectos reales pasan a `!sin_passed` y cuentan con 0.
- **Efecto:** los 12 no implementados de AC6 y AC7 bajan la global de 72,6 a 55,5 (sección 7).
- **Qué hacer:** que el equipo decida una de dos:
  - restaurar la exclusión en la herramienta;
  - actualizar el protocolo (4.2, 5.5, 6.4, 7.3, 8.1 y la lista 11.2).
- **Mientras tanto:** informar siempre las dos cifras.

### C-9. Etiquetas desactualizadas en el `.md` (documental)

- **Lo que escribió la herramienta** en el campo 8 de `us-01-inicio-de-sesion.md` (copia de trabajo sin commit):
  - `sin_db` en AC1-001, AC1-002, AC2-001, AC2-002, AC6-001, AC6-002 y AC6-005, que es correcto: sus Ejecuciones no tocan la base;
  - `sin_passed` en AC1-003, AC2-004 y AC5-009.
- **Lo que pide el protocolo y no está:**
  - según 7.3, esos 3 son defectos reales y deberían ser `!sin_passed`;
  - según 5.5, los 12 no implementados deberían tener `sin_passed` y no tienen etiqueta.
- **Efecto:** con la herramienta actual (C-8) ninguna de las dos etiquetas cambia el cálculo, pero el `.md` dice lo contrario de lo que el QA concluye.
- **Qué hacer:** en la auditoría, cambiar las etiquetas según 7.3 y 5.5 cuando el equipo resuelva C-8.

### C-10. Riesgo de borrar el historial al correr pytest (operativo)

- **Qué pasa:** `pytest_sessionfinish` de `src/conftest.py` conserva las filas previas solo si `lector.fieldnames == campos` (19 columnas). La herramienta agregó `qa_observacion` y el CSV tiene 20. Cualquier `pytest -m us01` manual reemplaza `1-us-01.csv` por las filas nuevas.
- **Qué hacer:**
  - respaldar siempre antes de ejecutar (protocolo 6.3);
  - pedir que `conftest.py` conserve el historial si sus 19 columnas son un subconjunto de las del archivo, o que la herramienta guarde sus columnas en otro archivo.
- En este análisis se respaldaron los 9 CSV y se verificaron con `sha256sum` tras P1.

### C-11. Lecturas de verificación dentro de Ejecución (FP menor, constante)

- **Qué pasa:**
  - AC5-001, AC5-002, AC5-006, AC5-009 y AC5-011 llaman a `usuario.refresh_from_db()` en Ejecución;
  - AC3-003, AC3-006, AC4-009, AC5-005 y AC5-011 leen `client.session` en Ejecución, lo que puede consultar la tabla de sesiones.
- **Efecto:** cada lectura suma una consulta que no es del código bajo prueba. Es constante en el historial, así que no crea saltos, pero infla los valores absolutos.
- **Qué hacer:** guardar en Ejecución solo las respuestas y leer el estado en Verificación. Cuando el valor intermedio se necesite, es aceptable dejarlo, anotado en las Notas del caso.

### C-12. Duplicadas contadas entre peticiones (FP conocido)

- **Qué pasa:** `consultas_duplicadas` cuenta como duplicada la misma sentencia hecha en peticiones distintas del mismo test. Valores: AC4-008, 22; AC5-006, 37; AC5-010, 36. Son sobre todo repeticiones legítimas entre intentos.
- **Efecto:** la métrica es absoluta y no baja la salud, pero el número no sirve para detectar duplicados reales (protocolo 7.2).
- **La duplicada real de R-1 se ve limpia en AC4-001**, que hace una sola petición: 1 duplicada en 7 consultas.

---

## 5. Defectos reales y observación real menor

### D-1. El bloqueo se evita con espacios alrededor del correo (Crítica). Caso AC5-009

- **Síntoma en el CSV:** falla en todos los commits desde `283a6c6` con `assert False` (la aserción no tiene mensaje).
- **Causa en `main`:** en `src/personas/views.py`, `entrar` busca al usuario con `Usuario.objects.filter(email__iexact=request.POST.get("username", "")).first()`, con el valor crudo, sin quitar espacios.
  - Si el correo trae espacios, la búsqueda no encuentra a nadie: no se cuenta el fallo ni se revisa el bloqueo.
  - En cambio, `form.is_valid()` autentica con el valor ya limpio.
- **Confirmación (7.4):**
  - E2a: 5 fallos con espacios no cuentan nada.
  - E2b: con la cuenta bloqueada, la clave correcta con un espacio delante del correo entra (`204`).
- **Por qué es Crítica:** anula AC5 entero. Permite adivinar claves sin límite y saltarse un bloqueo vigente.
- **Qué hacer:** reportar al desarrollador. Desde QA, agregar mensajes a las aserciones del test (`assert bloqueado_tras_variantes, "Las variantes con espacios no cuentan como intentos fallidos"`) para que el CSV explique el fallo (protocolo 5.3).

### D-2. El formulario de ingreso no declara `method="post"` (Media). Caso AC2-004

- **Síntoma:** falla desde `283a6c6` con `assert 'get' == 'post'`.
- **Causa:** `_formulario_ingreso.html` declara `hx-post`, pero no `method`. Si htmx no carga (sin JavaScript, error de red o de CSP), el navegador envía el formulario por `GET` y la contraseña queda en la URL, el historial y los registros del proxy.
- **Confirmación:** E4. El resto del test pasa: el servidor no autentica por `GET`.
- **Matiz de alcance:** AC2 pide ocultar los caracteres; el envío por POST es una interpretación del caso. Si el equipo decide que sin JavaScript no hay soporte, el fallo dejaría de ser un defecto del criterio, pero seguiría siendo un riesgo de seguridad. El hecho técnico es seguro; su peso depende de esa decisión.

### D-3. `/login/?next=` pierde el destino (Media). Caso AC1-003

- **Síntoma:**
  - de `435667d` hasta antes de `78208b6` falla con `NoReverseMatch: mis_solicitudes`: el Setup hace `reverse("mis_solicitudes")`, una ruta que crea US-09 en `78208b6` (anacronismo por depender de otra historia, protocolo 5.4);
  - en `78208b6` y `124ae67` falla con `assert None is not None`, en la parte del `next` directo, que aún no existía (anacronismo);
  - desde `73fdaab` falla siempre con "La redirección desde /login/ perdió el parámetro ?next=."
- **Causa:** `src/oev/urls.py`, línea 24: `RedirectView.as_view(pattern_name="login_solicitante", permanent=True)` sin `query_string=True`. La línea 113 (`admin/login/`) sí lo usa, y ese es el precedente.
- **Confirmación:** E3.
- **Matiz de alcance:** preservar `next` desde una ruta heredada va más allá del texto literal de AC1 ("mostrar un formulario…"). El protocolo 9.1 lo pone como ejemplo de prioridad Media. Si el equipo no considera `/login/` parte de la historia, el caso debería moverse o retirarse, no ignorarse.

### R-1. `Parametros` se lee dos veces en cada intento fallido (Baja)

- **Causa:** en `entrar`, `_registrar_fallo` y `_con_error` llaman cada uno a `Parametros.cargar()` (`get_or_create(pk=1)`), lo que repite el mismo `SELECT` en cada intento fallido.
- **Evidencia:**
  - E1;
  - AC4-001 con 1 duplicada en 7 consultas;
  - salto de +1 lectura por intento fallido en `b7b9a84`, visible en AC2-003, AC4-008, AC5-002, AC5-006 y AC5-007.
- **Efecto en la salud:** ninguno (C-12). Es código de US-01 y el costo es real, aunque pequeño.

---

## 6. Análisis test por test

Formato de cada test:

- **Salud** del informe y métricas bajo 100 (puntaje).
- **Resultado:** cuándo pasa.
- **Veredicto.**
- **Por qué.**
- **Qué hacer.**
- **¿Se descarta con certeza?**

### AC1: Formulario

#### Caso AC1-001 · Visualización del formulario

- **Salud:** 100. **Resultado:** PASSED en 49 commits desde `283a6c6` (antes, C-7).
- **Veredicto:** Sano.
- **Por qué:** oráculos literales (etiquetas, `type`, `required`, `autocomplete`, texto del botón) que coinciden con el criterio. Etiqueta `sin_db` correcta. Memoria estable.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?** Sí.

#### Caso AC1-002 · Contrato de envío y CSRF

- **Salud:** 53. Bajo 100: `memoria_peak_mb` 13, `memoria_final_mb` 0. **Resultado:** PASSED en 49 commits desde `283a6c6`.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:**
  - La memoria sube de 0,196 a 0,205 MB (+9 KB) en 60 commits, con el mayor escalón en `9d2b77c` (+5 KB, whitenoise). La tolerancia es de 0 a 0,5 KB y el objetivo es el mínimo histórico (`min_especial`).
  - El test no ejecuta código propio de US-01 que haya cambiado.
- **Observación de la prueba:** `assert "_auth_user_id" not in cliente_csrf.session` no puede fallar: los dos `POST` reciben `403` del middleware CSRF antes de llegar a la vista. No es un falso positivo (las aserciones de `403` sí prueban el criterio), pero es una aserción vacía. El token inválido sí se valida: el `GET` previo del Setup fija la cookie, como pide el protocolo 7.1.
- **Qué hacer:**
  - Aplicar C-1.
  - Reemplazar la aserción vacía por una que pueda fallar, por ejemplo que `usuario.last_login` siga en `None`, o retirarla.
- **¿Se descarta con certeza?** El escalón de `9d2b77c`, sí (es global, C-1). El resto de la deriva (4 KB en 60 commits), solo con el filtro por archivo de C-1.

#### Caso AC1-003 · Ruta heredada `/login/` con `next`

- **Salud:** 0 (sin PASSED). **Resultado:** FAILED en todos los commits.
- **Veredicto:** Defecto real (D-3).
- **Por qué:** sección 5, D-3. El fallo es la misma aserción del oráculo desde `73fdaab` y se reprodujo con E3.
- **Observación de la prueba:** el destino `next` se obtiene con `reverse("mis_solicitudes")`, una ruta de US-09. Con un destino que exista desde `283a6c6` (por ejemplo `/solicitar/`), el tramo anacrónico sería más corto y el fallo real se vería desde antes.
- **Qué hacer:**
  - Reportar D-3.
  - Usar un destino `next` que no dependa de otra historia.
  - Etiqueta `!sin_passed` cuando se resuelva C-8.
  - Confirmar con el equipo si la ruta heredada es parte de US-01.
- **¿Se descarta con certeza?** Que el comportamiento existe, sí. Que sea un defecto de AC1, depende de esa decisión de alcance.

#### Caso AC1-004 · Correo conservado y foco tras un error

- **Salud:** 82. Bajo 100: `memoria_peak_mb` 0, `memoria_final_mb` 17. **Resultado:** PASSED en 21 commits desde `48375c8`, el commit de US-01 que agregó el `autofocus` condicional.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:** la memoria sube +5 KB en `9d2b77c` y +1 KB en `fe9d8f1`, ambos ajenos al formulario. Ventana de 21 commits (C-7).
- **Observación de alcance:** el criterio AC1 no habla del foco ni de conservar el correo; es usabilidad agregada por el caso. No cambia el veredicto.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí para el escalón de `9d2b77c`; el resto queda dentro del ruido.

### AC2: Ocultamiento de la contraseña

#### Caso AC2-001 · Enmascaramiento por defecto

- **Salud:** 100. **Resultado:** PASSED en 49 commits.
- **Veredicto:** Sano.
- **Por qué:** comprueba `type="password"` y valor vacío, que es lo que pide el criterio.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?** Sí.

#### Caso AC2-002 · Control de visibilidad en el cliente

- **Salud:** 100. **Resultado:** PASSED en 49 commits.
- **Veredicto:** Sano en lo que pytest puede ver. Cobertura parcial.
- **Por qué:** verifica los atributos Alpine que entrega el servidor (`x-data`, `:type`, `x-model`, casilla sin `name` ni `checked`), no que el navegador oculte y muestre de verdad (ADR-G-13).
- **Qué hacer:** cubrir el comportamiento con la prueba de navegador que propone ADR-G-13.
- **¿Se descarta con certeza?** El resultado del servidor, sí. El comportamiento visible, no con pytest.

#### Caso AC2-003 · La contraseña no se expone tras un error

- **Salud:** 70. Bajo 100: `consultas_db` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0. **Resultado:** PASSED en 49 commits.
- **Veredicto:** Resultado real, salud FP (C-2, C-3, C-1).
- **Por qué:**
  - Consultas: 12, 15 en `b7b9a84` (R-1 y la lectura de `Parametros`, que es US-01 y está en la ventana), 21 en `2aa7fc9` (+2 por cada uno de los 3 fallos guardados, C-3). El objetivo es la mediana (15).
  - Memoria: +15 KB acumulados en `73fdaab`, `48375c8` y `9d2b77c` (C-1).
  - Sin la memoria y contando lectura + escritura, la salud es 100.
- **Qué hacer:** C-3 y C-1.
- **¿Se descarta con certeza?** Sí para las consultas. La memoria como en C-1.

#### Caso AC2-004 · Envío por POST

- **Salud:** 0 (sin PASSED). **Resultado:** FAILED desde `283a6c6`.
- **Veredicto:** Defecto real (D-2).
- **Por qué:** sección 5, D-2.
- **Qué hacer:**
  - Reportar D-2.
  - `!sin_passed` cuando se resuelva C-8.
  - Agregar mensaje a la aserción (`"El formulario no declara method=post: sin htmx envía por GET"`).
- **¿Se descarta con certeza?** El hecho, sí. Su peso depende de la decisión sobre el soporte sin JavaScript.

### AC3: Inicio de sesión exitoso

#### Caso AC3-001 · Ingreso exitoso y redirección al panel

- **Salud:** 53. Bajo 100: `duracion_ejecucion` 5, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 1, `memoria_final_mb` 25. **Resultado:** PASSED en 49 commits.
- **Veredicto:** Resultado real, salud FP (C-4, C-2, C-3, C-1).
- **Por qué:**
  - La Ejecución incluye `client.get("/solicitar/")`, el panel de US-02.
  - Tiempo: de 0,042 s (la mayor parte del historial) a 0,060 s, con objetivo en la mediana (0,047).
  - Consultas: de 22 a 36, con saltos en `f6ba198` +5, `dc057b4` +3, `78208b6` −3, `2865189` +2, `8d11c4c` +1, `da01bef` +1, `29a9106` +1, `2aa7fc9` +2, `d7a12ff` +1 y `7770bef` +1.
  - Memoria: de 0,75 a 1,17 MB (`f6ba198` +200 KB, `da01bef` +45 KB, `7770bef` +97 KB).
  - El objetivo de consultas es el mínimo tras `78208b6` (C-2).
  - El `POST` de ingreso no cambia.
  - Corregidas C-1 y C-3, la salud sigue en 63 por C-4.
- **Qué hacer:** llevar el `GET` del panel a Verificación (C-4) y aplicar C-1 y C-3.
- **¿Se descarta con certeza?** Sí, después de mover el `GET`. Hoy no se puede separar el costo del ingreso del costo del panel.

#### Caso AC3-002 · Persistencia y cierre de la sesión

- **Salud:** 64. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 38. **Resultado:** PASSED en 26 commits desde `2865189`.
- **Veredicto:** Resultado real, salud FP (C-4, C-3, C-1). Riesgo de anacronismo por diseño.
- **Por qué:**
  - Mide en Ejecución `/solicitar/`, `/solicitar/mis-solicitudes/` (US-09) y `/solicitar/mis-sanciones/` (US-10).
  - Consultas de 46 a 56 por `8d11c4c`, `da01bef`, `29a9106`, `d7a12ff`, `7770bef` y `2aa7fc9`.
  - El test no pudo pasar antes de `2865189` porque depende de la ruta de US-10, aunque la sesión de US-01 funciona desde `283a6c6`. El CSV lo muestra: `[200, 404, 404]` desde `283a6c6`, `[200, 200, 404]` desde `78208b6` (llega la ruta de US-09) y PASSED desde `2865189` (llega la de US-10). La ventana de 26 commits es un artefacto de esa dependencia (protocolo 5.4).
  - Corregidas C-1 y C-3, la salud sigue en 75.
- **Qué hacer:** usar una sola vista protegida estable (`/solicitar/`), dejar en Ejecución solo el ingreso y el `POST /logout/`, y comprobar las vistas en Verificación.
- **¿Se descarta con certeza?** Sí, después del cambio.

#### Caso AC3-003 · Normalización del correo

- **Salud:** 85. Bajo 100: `consultas_db` 0, `memoria_peak_mb` 75, `memoria_final_mb` 76. **Resultado:** PASSED en 41 commits desde `b7b9a84`.
- **Veredicto:** Resultado real, salud FP (C-3, C-1).
- **Por qué:**
  - Consultas: de 64 a 72 en `2aa7fc9` (4 ingresos exitosos que guardan `last_login`, +2 cada uno).
  - Memoria a 5 o 6 KB del mínimo histórico (`min_especial`).
  - Sin estos artefactos, 100.
- **Observación:** este test pasa porque la autenticación limpia los espacios. D-1 muestra que la búsqueda del bloqueo no los limpia: la normalización es inconsistente dentro de la misma vista. AC3-003 no puede detectarlo; lo detecta AC5-009.
- **Qué hacer:** C-3 y C-1. Mover `client.session.get` a Verificación (C-11).
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-004 · Redirección a `next` válido

- **Salud:** 89. Bajo 100: `consultas_db` 0, `memoria_final_mb` 90. **Resultado:** PASSED en 38 commits desde `73fdaab`, cuando apareció `next`.
- **Veredicto:** Resultado real, salud FP (C-4, C-3, C-1).
- **Por qué:** las consultas suben de 17 a 22. `2865189` +1 y `da01bef` +2 vienen de abrir `/solicitar/mis-solicitudes/` (US-09) en Ejecución; `2aa7fc9` +2 es C-3.
- **Qué hacer:** llevar el `GET` del destino a Verificación.
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-005 · Protección contra redirección abierta

- **Salud:** 84. Bajo 100: `consultas_db` 0, `memoria_peak_mb` 71, `memoria_final_mb` 71. **Resultado:** PASSED en 49 commits.
- **Veredicto:** Resultado real, salud FP (C-3, C-1).
- **Por qué:** las consultas pasan de 60 a 68 en `2aa7fc9` (4 ingresos, C-3). La memoria está a 6 KB del mínimo (`min_especial`). Los cuatro valores maliciosos (https, http, `//` y `javascript:`) cubren los casos clásicos.
- **Qué hacer:** C-3 y C-1.
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-006 · Puerta de ingreso con sesión activa

- **Salud:** 53. Bajo 100: `duracion_ejecucion` 5, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 21. **Resultado:** PASSED en 49 commits.
- **Veredicto:** Resultado real, salud FP (C-4, C-2, C-3, C-1). **Posible FP del resultado** por un oráculo ambiguo.
- **Por qué:**
  - Mide en Ejecución `/` y `/solicitar/` dos veces: consultas de 54 a 70, lectura de 26 a 37, tiempo de 0,067 a 0,082 s, con los mismos commits que AC3-001.
  - Usa `force_login`, así que no ejercita el formulario de US-01. La señal `last_login` también suma el C-3.
  - Corregidas C-1 y C-3, sigue en 63.
- **Observaciones de la prueba:**
  - `assert puerta_a.status_code in (200, 302)` acepta los dos comportamientos posibles: mostrar el formulario o redirigir al panel. Con eso el test no puede fallar en ese punto. El criterio no decide cuál es el correcto.
  - El escenario 2 (cuenta solo Validador por la puerta del solicitante) prueba la regla de ADR-G-10, que pertenece a US-08 AC5.
- **Qué hacer:**
  - Decidir con el equipo el comportamiento de la puerta con sesión activa y poner el literal.
  - Llevar los `GET` a Verificación (C-4).
  - Dejar el escenario 2 referenciado a ADR-G-10, o moverlo a US-08.
- **¿Se descarta con certeza?** La salud, sí después de mover los `GET`. El resultado de la primera aserción, no mientras acepte dos valores.

#### Caso AC3-007 · Varios roles

- **Salud:** 84. Bajo 100: `consultas_db` 0, `memoria_peak_mb` 71, `memoria_final_mb` 73. **Resultado:** PASSED en 49 commits.
- **Veredicto:** Resultado real, salud FP (C-3, C-1). Alcance mixto.
- **Por qué:** las consultas pasan de 57 a 63 en `2aa7fc9` (3 ingresos, C-3). La memoria está a 6 KB del mínimo.
- **Observación de alcance:** la parte de `HX-Redirect: /solicitar/` es de US-01 y de ADR-G-10. La parte de `GET /`, que lleva a `/configuracion/bloques/`, `/validador/` o `/apoyo/` según la jerarquía de roles, prueba la raíz de US-08 o US-04, no US-01.
- **Qué hacer:** C-3 y C-1. Referenciar ADR-G-10 en las Notas del caso o mover la parte de la raíz a US-08.
- **¿Se descarta con certeza?** Sí.

### AC4: Mensaje de error genérico

#### Caso AC4-001 · Clave incorrecta con correo registrado

- **Salud:** 70. Bajo 100: `consultas_db` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0. **Resultado:** PASSED en 41 commits desde `b7b9a84`.
- **Veredicto:** Resultado real, salud FP (C-3, C-1).
- **Por qué:**
  - Consultas: de 5 a 7 en `2aa7fc9`. E1 las desglosa una a una: los dos marcadores nuevos son `SAVEPOINT` y `RELEASE`.
  - Memoria: +6 KB en `48375c8` y `9d2b77c`.
  - Su única duplicada es R-1.
- **Qué hacer:** C-3 y C-1. Reportar R-1.
- **¿Se descarta con certeza?** Sí para las consultas; la memoria como en C-1.

#### Caso AC4-002 · Mayúsculas en la contraseña

- **Salud:** 71. Bajo 100: `consultas_db` 0, `memoria_peak_mb` 13, `memoria_final_mb` 0. **Resultado:** PASSED en 41 commits.
- **Veredicto:** Resultado real, salud FP (C-3, C-1).
- **Por qué:** las consultas pasan de 15 a 21 (3 variantes que fallan, +2 cada una). La memoria sube +8 KB en `48375c8` y `9d2b77c`.
- **Qué hacer:** C-3 y C-1.
- **¿Se descarta con certeza?** Sí para las consultas.

#### Caso AC4-003 · Correo no registrado

- **Salud:** 81. Bajo 100: `memoria_peak_mb` 0, `memoria_final_mb` 14. **Resultado:** PASSED en 41 commits.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:** no hay usuario que guardar, así que no hay salto en `2aa7fc9`. Eso confirma C-3 por contraste. Solo la memoria (+6 KB globales) baja la salud.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Como C-1.

#### Caso AC4-004 · Prevención de enumeración

- **Salud:** 71. Bajo 100: `consultas_db` 0, `memoria_peak_mb` 14, `memoria_final_mb` 0. **Resultado:** PASSED en 41 commits.
- **Veredicto:** Resultado real, salud FP (C-3, C-1).
- **Por qué:** las consultas pasan de 8 a 10 (1 fallo con cuenta existente). Compara el HTML completo de las dos respuestas, que es un oráculo fuerte.
- **Observación:** el conteo de consultas difiere entre cuenta existente e inexistente (la existente guarda el contador). Es un canal lateral de tiempo que este test no mide. No es un falso positivo, pero la enumeración por tiempo queda sin cubrir.
- **Qué hacer:** C-3 y C-1. Si el equipo lo considera, agregar un caso de tiempo con tolerancia amplia, sabiendo que en pytest será poco confiable.
- **¿Se descarta con certeza?** Sí para lo que prueba.

#### Caso AC4-005 · Campos vacíos o incompletos

- **Salud:** 71. Bajo 100: `consultas_db` 0, `memoria_peak_mb` 12, `memoria_final_mb` 0. **Resultado:** PASSED en 41 commits.
- **Veredicto:** Resultado real, salud FP (C-3, C-1).
- **Por qué:** las consultas pasan de 10 a 12: la única combinación con correo existente cuenta un fallo.
- **Qué hacer:** C-3 y C-1.
- **¿Se descarta con certeza?** Sí para las consultas.

#### Caso AC4-006 · Correo con formato inválido

- **Salud:** 83. Bajo 100: `memoria_peak_mb` 14, `memoria_final_mb` 12. **Resultado:** PASSED en 41 commits.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:** ningún correo existe, así que no hay `save` ni salto de consultas. Solo la memoria baja la salud.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Como C-1.

#### Caso AC4-007 · Cuenta desactivada o sin rol de Solicitante

- **Salud:** 64. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 24, `memoria_final_mb` 17. **Resultado:** PASSED en 41 commits.
- **Veredicto:** Resultado real, salud FP (X de US-08, C-3, C-1). Hay un hueco de oráculo.
- **Por qué:**
  - Consultas: de 18 a 23 en `2aa7fc9`, y lectura de 16 a 17.
  - Desglose: el intento de la cuenta desactivada (A) y el de referencia (D) guardan el contador (+4, C-3). Al guardar a A, que está inactiva, `Usuario.save` ejecuta `impedir_quedar_sin_administrador` (`SELECT … FOR UPDATE`, +1 lectura). Es una lectura real, pero la agregó US-08.
  - Corregidas C-1 y C-3, sigue en 75 por esa lectura.
  - El mensaje genérico para la cuenta desactivada es el decidido en ADR-G-01.
- **Observación:** cada intento fallido sobre una cuenta desactivada suma `intentos_fallidos` y bloquea filas de usuarios. El test solo comprueba que B y C quedan en 0, no qué pasa con A. Nadie decidió si una cuenta desactivada debe acumular intentos.
- **Qué hacer:** C-3 y C-1. Proponer al equipo que se decida y se agregue la aserción sobre `usuario_a.intentos_fallidos`.
- **¿Se descarta con certeza?** Sí: la lectura extra viene de `2aa7fc9`, que es de US-08.

#### Caso AC4-008 · Entradas maliciosas

- **Salud:** 72. Bajo 100: `consultas_db` 0, `memoria_peak_mb` 10, `memoria_final_mb` 10. **Resultado:** PASSED en 49 commits.
- **Veredicto:** Resultado real, salud FP (C-3, C-1). Oráculo de baja potencia en la parte SQL.
- **Por qué:**
  - Consultas: de 30 a 40 en `b7b9a84` (R-1 y `Parametros`, por 10 intentos) y de 40 a 50 en `2aa7fc9` (5 cargas en la clave con la cuenta existente, +2 cada una).
  - Duplicadas: 22 (C-12).
- **Observaciones de la prueba:**
  - La parte de inyección SQL apenas puede fallar a través del ORM: solo comprueba que el total de usuarios no cambia. Es un control de regresión, no una prueba de que exista protección.
  - Las 5 cargas en el campo de la clave son 5 fallos seguidos y bloquean la cuenta. El test no lo afirma ni lo menciona. Si un día el bloqueo cambiara, este test no lo notaría, y si el orden de las cargas cambiara, las últimas se evaluarían contra una cuenta bloqueada.
  - La parte XSS sí prueba el autoescapado (el correo se devuelve en `value`).
- **Qué hacer:** C-3 y C-1. Anotar en las Notas que la cuenta queda bloqueada, o usar dos cuentas. Aceptar que la parte SQL es solo de regresión.
- **¿Se descarta con certeza?** Sí para la salud.

#### Caso AC4-009 · Reintento exitoso tras un fallo

- **Salud:** 73 en el informe (72 recalculado, por redondeo). Bajo 100: `consultas_db` 0, `memoria_peak_mb` 14, `memoria_final_mb` 11. **Resultado:** PASSED en 41 commits.
- **Veredicto:** Resultado real, salud FP (C-3, C-1).
- **Por qué:** las consultas pasan de 24 a 30 (3 `save`: el fallo, el reinicio y `last_login`).
- **Qué hacer:** C-3 y C-1. Mover `client.session.get` a Verificación (C-11).
- **¿Se descarta con certeza?** Sí para las consultas.

### AC5: Bloqueo temporal

#### Caso AC5-001 · Bloqueo tras 5 fallos

- **Salud:** 71. Bajo 100: `consultas_db` 0, `memoria_peak_mb` 4, `memoria_final_mb` 8. **Resultado:** PASSED en 41 commits.
- **Veredicto:** Resultado real, salud FP (C-3, C-1, C-11).
- **Por qué:** las consultas pasan de 29 a 39 (5 fallos guardados, +2 cada uno). La memoria sube +13 KB en `73fdaab`, `48375c8` y `9d2b77c`. `refresh_from_db` está en Ejecución.
- **Qué hacer:** C-3, C-1 y C-11.
- **¿Se descarta con certeza?** Sí para las consultas.

#### Caso AC5-002 · Cuatro fallos no bloquean

- **Salud:** 71. Bajo 100: `consultas_db` 0, `memoria_peak_mb` 5, `memoria_final_mb` 5. **Resultado:** PASSED en 49 commits.
- **Veredicto:** Resultado real, salud FP (C-3, C-1, C-11).
- **Por qué:** consultas de 29 a 33 en `b7b9a84` (R-1, por 4 fallos) y de 33 a 45 en `2aa7fc9` (6 `save`).
- **Qué hacer:** C-3, C-1 y C-11.
- **¿Se descarta con certeza?** Sí.

#### Caso AC5-003 · Credenciales correctas durante el bloqueo

- **Salud:** 82. Bajo 100: `memoria_peak_mb` 20, `memoria_final_mb` 0. **Resultado:** PASSED en 41 commits.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:**
  - Con la cuenta bloqueada no se guarda nada, así que no hay salto de consultas.
  - El bloqueo se fija con `update()` en el Setup, lo que evita `save` y es correcto.
  - Usa el correo exacto, así que no ve D-1.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Como C-1.

#### Caso AC5-004 · Los intentos durante el bloqueo no extienden el plazo

- **Salud:** 95. Bajo 100: `memoria_final_mb` 50. **Resultado:** PASSED en 41 commits.
- **Veredicto:** Sano. Salud FP menor (C-1).
- **Por qué:** `memoria_final_mb` es 0,109 frente a un objetivo de 0,108 (1 KB, dentro del ruido). El bloqueo se arma en el Setup y la Ejecución solo contiene los intentos durante el bloqueo, que es un buen aislamiento de fases.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí: 1 KB está por debajo de la mediana del ruido sobre código idéntico.

#### Caso AC5-005 · Vencimiento del bloqueo y nuevo acceso

- **Salud:** 87. Bajo 100: `consultas_db` 0, `memoria_peak_mb` 67. **Resultado:** PASSED en 41 commits.
- **Veredicto:** Resultado real, salud FP (C-3, C-1).
- **Por qué:** las consultas pasan de 22 a 26 (el éxito guarda el reinicio y `last_login`). La memoria está en 0,394 frente a 0,393 (`min_especial`), dentro del ruido. Los bordes de 14:59 y 15:01 se controlan con `mock.patch` del reloj.
- **Observación:** no prueba los 15:00 exactos. El criterio no fija ese borde (ADR-G-16 decide la duración, no el instante).
- **Qué hacer:** C-3 y C-1.
- **¿Se descarta con certeza?** Sí.

#### Caso AC5-006 · El contador se reinicia tras un ingreso exitoso

- **Salud:** 70. Bajo 100: `consultas_db` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0. **Resultado:** PASSED en 49 commits.
- **Veredicto:** Resultado real, salud FP (C-3, C-1, C-11, C-12).
- **Por qué:** consultas de 59 a 66 en `b7b9a84` y de 66 a 88 en `2aa7fc9` (11 `save`). Tres `refresh_from_db` en Ejecución. 37 duplicadas, entre peticiones.
- **Qué hacer:** C-3, C-1 y C-11.
- **¿Se descarta con certeza?** Sí para las consultas.

#### Caso AC5-007 · El bloqueo es por cuenta

- **Salud:** 71. Bajo 100: `consultas_db` 0, `memoria_peak_mb` 6, `memoria_final_mb` 7. **Resultado:** PASSED en 49 commits.
- **Veredicto:** Resultado real, salud FP (C-3, C-1).
- **Por qué:** consultas de 31 a 36 en `b7b9a84` y de 36 a 48 en `2aa7fc9` (6 `save`).
- **Qué hacer:** C-3 y C-1.
- **¿Se descarta con certeza?** Sí.

#### Caso AC5-008 · El bloqueo persiste entre sesiones

- **Salud:** 70. Bajo 100: `consultas_db` 0, `memoria_peak_mb` 3, `memoria_final_mb` 0. **Resultado:** PASSED en 41 commits.
- **Veredicto:** Resultado real, salud FP (C-3, C-1).
- **Por qué:** consultas de 28 a 38 (5 fallos guardados). Usa dos clientes distintos, lo que prueba de verdad que el bloqueo vive en el servidor.
- **Qué hacer:** C-3 y C-1.
- **¿Se descarta con certeza?** Sí.

#### Caso AC5-009 · Evasión del bloqueo con variantes del correo

- **Salud:** 0 (sin PASSED). **Resultado:** FAILED desde `283a6c6` con `assert False`. Antes, el tramo anacrónico.
- **Veredicto:** Defecto real, Crítica (D-1).
- **Por qué:**
  - De las 5 variantes, las 2 con espacios no se cuentan, así que tras ellas la cuenta no queda bloqueada.
  - La primera aserción del oráculo falla siempre.
  - E2a y E2b lo confirman sin pytest. E2b muestra además que un bloqueo vigente se salta con un espacio.
- **Observación de la prueba:**
  - Las aserciones no tienen mensaje, así que el CSV solo dice `assert False` (protocolo 5.3).
  - El test no cubre el caso de E2b (bloqueo hecho con el correo exacto y saltado con espacios), que es el más grave.
- **Qué hacer:**
  - Reportar D-1.
  - Agregar mensajes a las aserciones y un tramo para E2b.
  - `!sin_passed` cuando se resuelva C-8.
- **¿Se descarta con certeza?** Sí: el defecto se confirmó por dos vías.

#### Caso AC5-010 · No revela la existencia de la cuenta tras muchos fallos

- **Salud:** 71. Bajo 100: `consultas_db` 0, `memoria_peak_mb` 0, `memoria_final_mb` 6. **Resultado:** PASSED en 41 commits.
- **Veredicto:** Resultado real, salud FP (C-3, C-1, C-12).
- **Por qué:** las consultas pasan de 46 a 56 (5 fallos guardados; el 6.º ya está bloqueado y no guarda). Compara el HTML de las respuestas 5.ª y 6.ª de cada cuenta y busca las palabras "cuenta bloqueada" y "restante".
- **Observación:** como en AC4-004, el número de consultas difiere entre cuenta existente e inexistente (canal de tiempo no cubierto). Además, por D-1, un atacante puede seguir probando claves con espacios sin llegar nunca al bloqueo.
- **Qué hacer:** C-3 y C-1.
- **¿Se descarta con certeza?** Sí para la salud.

#### Caso AC5-011 · Parámetros configurables

- **Salud:** 71. Bajo 100: `consultas_db` 0, `memoria_peak_mb` 4, `memoria_final_mb` 4. **Resultado:** PASSED en 41 commits.
- **Veredicto:** Resultado real, salud FP (C-3, C-1, C-11).
- **Por qué:** las consultas pasan de 38 a 48 (3 fallos, el reinicio y `last_login`). Comprueba el mensaje con 3 intentos y 7 minutos y los bordes de 6 y 7:01 minutos (ADR-G-16).
- **Observación:** solo comprueba el mensaje del último fallo y no el texto del intento rechazado durante el bloqueo. Es una cobertura parcial, no un falso positivo.
- **Qué hacer:** C-3, C-1 y C-11.
- **¿Se descarta con certeza?** Sí.

### AC6: Solicitud de cambio de contraseña

#### Caso AC6-001 · Opción de cambio visible

- **Salud:** 100. **Resultado:** PASSED en 49 commits.
- **Veredicto:** Sano.
- **Por qué:** comprueba el enlace a `/clave/`, que no depende del mecanismo (enlace o código).
- **Qué hacer:** nada.
- **¿Se descarta con certeza?** Sí.

#### Caso AC6-002 · Formulario de solicitud

- **Salud:** 100. Bajo 100: `memoria_peak_mb` 98. **Resultado:** PASSED en 49 commits.
- **Veredicto:** Salud real. **Posible FP del resultado** frente al criterio vigente.
- **Por qué:**
  - Afirma el botón con el texto literal "Enviar enlace". Desde ADR-01-01 (aceptada), AC6 dice que el cambio "se hace con el código de 6 dígitos de AC7, que … reemplaza al enlace de recuperación".
  - El test pasa porque comprueba la implementación de hoy, que el criterio ya descarta. Es el caso que el protocolo 5.3 advierte: "El oráculo es el criterio, no la implementación".
  - El 98 de memoria es la bajada de `9d2b77c`, una mejora.
- **Qué hacer:** según ADR-G-14 y el protocolo 5.3, el literal del botón lo escribe quien implemente el código, en ese mismo pull request. Hasta entonces, el oráculo debería decir que existe un botón de envío sin fijar su texto, o el caso debería anotar que "Enviar enlace" se cambiará con ADR-01-01.
- **¿Se descarta con certeza?** Que el oráculo contradice el criterio, sí: está en el texto. La estructura restante del formulario (título, CSRF, campo, volver) es real.

#### Caso AC6-003 · Solicitud con correo registrado

- **Salud:** 0. **Resultado:** SKIPPED en todos los commits ("Pendiente de implementación").
- **Veredicto:** No implementado.
- **Por qué:** el caso espera el correo con el código de 6 dígitos (ADR-01-01), que no existe. Su 0 viene de C-8. El Setup se ejecuta antes del `skip`, pero no aporta métricas útiles.
- **Qué hacer:** etiqueta `sin_passed` (protocolo 5.5) cuando se resuelva C-8.
- **¿Se descarta con certeza?** Sí: no hay ninguna fila FAILED.

#### Caso AC6-004 · Solicitud con correo no registrado

- **Salud:** 100. Bajo 100: `memoria_final_mb` 98. **Resultado:** PASSED en 53 commits desde `435667d`.
- **Veredicto:** Sano.
- **Por qué:** la confirmación neutra ("Revisa tu correo") y que no se envíe ningún correo valen para el enlace y para el código. Ventana de 53 commits (C-7).
- **Qué hacer:** nada.
- **¿Se descarta con certeza?** Sí.

#### Caso AC6-005 · Correo vacío o inválido en la recuperación

- **Salud:** 99. Bajo 100: `memoria_peak_mb` 98, `memoria_final_mb` 98. **Resultado:** PASSED en 53 commits desde `435667d`.
- **Veredicto:** Sano. Oráculo menos estricto.
- **Por qué:** comprueba `"email" in response.context["form"].errors`, que lee el formulario del código en vez de un literal (protocolo 5.3). Es aceptable porque el criterio solo pide rechazar. `sin_db` es correcto.
- **Qué hacer:** si se quiere un oráculo literal, comprobar el texto del error en el HTML.
- **¿Se descarta con certeza?** Sí.

#### Caso AC6-006 · Flujo completo de restablecimiento

- **Salud:** 0. **Resultado:** SKIPPED en todos los commits.
- **Veredicto:** No implementado (ADR-01-01). Su 0 viene de C-8.
- **Qué hacer:** `sin_passed` cuando se resuelva C-8.
- **¿Se descarta con certeza?** Sí.

#### Caso AC6-007 · Validación de la nueva contraseña

- **Salud:** 0. **Resultado:** SKIPPED en todos los commits.
- **Veredicto:** No implementado (ADR-01-01; la vigencia y el uso único pasaron a AC7-003 y AC7-004). C-8.
- **Qué hacer:** `sin_passed` cuando se resuelva C-8.
- **¿Se descarta con certeza?** Sí.

#### Caso AC6-008 · Cuentas en estado especial

- **Salud:** 0. **Resultado:** SKIPPED en todos los commits.
- **Veredicto:** No implementado (ADR-01-01). C-8.
- **Observación:** cuando se implemente, este caso es el lugar natural para probar D-1 en la recuperación (cuenta bloqueada y correo con espacios).
- **Qué hacer:** `sin_passed` cuando se resuelva C-8.
- **¿Se descarta con certeza?** Sí.

### AC7: Código de 6 dígitos

Los 8 casos están en `skip` en todos los commits: la funcionalidad no existe (ADR-01-01). Sus reglas las fija ADR-01-02 y sus literales los escribirá quien implemente (ADR-G-14). Todos tienen salud 0 por C-8 y su veredicto es **No implementado**. Lo que cambia entre ellos son los riesgos de diseño, que conviene resolver antes de que se activen.

#### Caso AC7-001 · Cambio con código vigente

- **Veredicto:** No implementado.
- **Riesgo:** ninguno adicional. Supone la llegada por correo, como confirma ADR-01-02.
- **Qué hacer:** `sin_passed` hasta implementar.

#### Caso AC7-002 · Formato del código

- **Veredicto:** No implementado.
- **Riesgo de falso negativo:** la nota del caso pide 20 códigos y cuenta con que alguno empiece por cero (1 − 0,9²⁰ ≈ 88 %). En el 12 % de las ejecuciones el caso del cero inicial no se ejercita y el test pasaría aunque el código pierda el cero.
- **Qué hacer:** fijar el generador con `mock.patch` para que entregue un valor con cero inicial, o generar hasta obtener uno, con un límite.
- **¿Se descarta con certeza?** No, tal como está escrito. Sí, con el cambio.

#### Caso AC7-003 · Vencimiento a los 10 minutos

- **Veredicto:** No implementado.
- **Riesgo:** el borde de las 10:00 exactas lo decide ADR-01-02 (ya no sirve). El caso usa 9:59 y 10:01. Conviene agregar las 10:00 exactas.

#### Caso AC7-004 · Código de un solo uso

- **Veredicto:** No implementado.
- **Riesgo:** ninguno adicional.

#### Caso AC7-005 · Un código nuevo anula el anterior

- **Veredicto:** No implementado.
- **Riesgo:** ninguno adicional.

#### Caso AC7-006 · Código incorrecto o mal formado

- **Veredicto:** No implementado.
- **Riesgo:** ninguno adicional. Envía las variantes eludiendo el navegador, lo que es correcto.

#### Caso AC7-007 · Código ligado a su cuenta

- **Veredicto:** No implementado.
- **Riesgo:** la nota anticipa que, si el formulario identifica la cuenta por la sesión, el caso tendrá que manipular ese dato. Hay que revisarlo al implementar para que no quede un test que no puede fallar.

#### Caso AC7-008 · Intentos fallidos sobre el código

- **Veredicto:** No implementado.
- **Riesgo documental:** la nota del caso dice "El criterio no fija cuántos intentos se toleran" y que el umbral "debe confirmarse", pero el texto vigente de AC7 ya dice "Tras 5 códigos incorrectos seguidos (el mismo umbral de AC5) queda anulado" (ADR-01-02, aceptada). La nota está desactualizada.
- **Riesgo técnico:** si el conteo de códigos fallidos busca la cuenta como lo hace hoy `entrar`, heredará D-1.
- **Qué hacer:** actualizar la nota en la próxima auditoría y agregar una variante del correo con espacios.

---

## 7. Salud global recalculada

Calculada con la reimplementación M1 sobre el mismo CSV:

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (todos, sin excluir nada) | 51 | 55,5 (informe: 56) |
| Regla del protocolo: excluir los 12 no implementados (`sin_passed`) y dejar los 3 defectos en 0 (`!sin_passed`) | 39 | **72,6** |
| Solo los tests con algún PASSED (antigua exclusión de todos los `sin_passed`) | 36 | 78,6 |
| Los 36 tests, sin las métricas de memoria (C-1) | 36 | 90,2 |
| Los 36 tests, sin memoria y con `consultas_db` = lectura + escritura (C-1 y C-3) | 36 | **96,6** |

Tests de los 36 que quedan bajo 100 en el último escenario:

| Test | Salud | Causa restante |
| --- | --- | --- |
| AC3-001 | 63 | C-4: panel de otras historias en Ejecución (tiempo y lecturas) |
| AC3-006 | 63 | C-4 |
| AC3-002 | 75 | C-4 |
| AC4-007 | 75 | +1 lectura `SELECT … FOR UPDATE` de US-08 (X) |

Con C-4 corregido, la previsión es que los tres AC3 suban a 100. La de AC4-007 se mantiene en 75 mientras US-08 conserve ese bloqueo al fallar una cuenta inactiva, y es correcto que se vea, pero no es costo de US-01.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Prioridad |
| --- | --- | --- | --- | --- |
| 1 | Reportar D-1 (bloqueo evitable con espacios) | Desarrollo, `personas/views.py` | AC5-009 | Crítica |
| 2 | Reportar D-2 (formulario sin `method="post"`) | Desarrollo, `_formulario_ingreso.html` | AC2-004 | Media |
| 3 | Reportar D-3 (`/login/` sin `query_string=True`) y confirmar el alcance | Desarrollo, `oev/urls.py`; equipo | AC1-003 | Media |
| 4 | Decidir si `sin_passed` vuelve a excluir o si se cambia el protocolo | Equipo, `qa-metricas` o protocolo | C-8 | Alta para la lectura del informe |
| 5 | No contar `SAVEPOINT`/`RELEASE` en `consultas_db` | `src/conftest.py` | C-3 (24 tests) | Alta |
| 6 | Piso de tolerancia de memoria ≥ 8 KB, memoria en 5 repeticiones y control vacío | `qa-metricas`, runner | C-1 (32 tests) | Alta |
| 7 | Tolerancia mínima en conteos y `min_especial` sin conteos | `qa-metricas` | C-2 | Media |
| 8 | Que `conftest.py` conserve el historial si el CSV tiene columnas extra | `src/conftest.py` | C-10 | Alta (riesgo de pérdida de datos) |
| 9 | Mover los `GET` de paneles y vistas protegidas a Verificación | AC3-001, AC3-002, AC3-004, AC3-006 | C-4 | Media |
| 10 | Mover `refresh_from_db` y `client.session` a Verificación | AC3-003, AC3-006, AC4-009, AC5-001, AC5-002, AC5-005, AC5-006, AC5-009, AC5-011 | C-11 | Baja |
| 11 | Neutralizar el literal "Enviar enlace" hasta implementar ADR-01-01 | AC6-002 | Posible FP del resultado | Media |
| 12 | Decidir el comportamiento de la puerta con sesión activa y fijar el literal | AC3-006, equipo | Oráculo ambiguo | Media |
| 13 | Mensajes en las aserciones | AC5-009, AC2-004 | Lectura del CSV (5.3) | Baja |
| 14 | Quitar la aserción vacía de CSRF | AC1-002 | Oráculo vacío | Baja |
| 15 | Decidir si una cuenta desactivada acumula intentos y afirmarlo | AC4-007, equipo | Hueco de oráculo | Baja |
| 16 | Anotar el bloqueo colateral, o usar dos cuentas | AC4-008 | Efecto no documentado | Baja |
| 17 | Fijar el generador del código en AC7-002 y agregar las 10:00 exactas en AC7-003 | AC7-002, AC7-003 | Falso negativo futuro | Baja |
| 18 | Actualizar la nota de AC7-008 | `.md` de la historia | Documental | Baja |
| 19 | Cambiar las etiquetas según 5.5 y 7.3 cuando se resuelva el punto 4 | `.md` de la historia | C-9 | Baja |
| 20 | Fecha del commit en el informe y filas copiadas fuera de σ | `qa-metricas` | C-5, C-6 | Baja |
| 21 | Reportar R-1 (doble lectura de `Parametros`) | Desarrollo, `personas/views.py` | R-1 | Baja |

---

## 9. Referencias

- Protocolo QA (`docs/tests/protocolo-qa.md`):
  - 4.2 (etiquetas), 5.3 (oráculos), 5.4 (historial), 5.5 (casos sin implementar);
  - 6.3 (cuidados), 6.4 (cálculo de salud);
  - 7.1 a 7.4 (auditoría, falsos positivos conocidos, `sin_passed`, reproducción);
  - 9.1 (prioridades).
- Decisiones de US-01 (`docs/adr/adr-us-01-inicio-de-sesion.md`):
  - ADR-01-01: el código de 6 dígitos reemplaza al enlace. Casos AC6-002, AC6-003, AC6-006 a AC6-008, AC7.
  - ADR-01-02: reglas del código. Casos AC7-003 y AC7-008.
- Decisiones generales (`docs/adr/adr-general.md`):
  - ADR-G-01: mensaje para la cuenta desactivada. Caso AC4-007.
  - ADR-G-10: puerta de ingreso y roles. Casos AC3-006 y AC3-007.
  - ADR-G-12: concurrencia en las pruebas. Revisada: no cubre casos de US-01.
  - ADR-G-13: pruebas en el navegador. Caso AC2-002.
  - ADR-G-14: literales de funciones no implementadas. Casos AC6-002 y AC7.
  - ADR-G-16: duración y configuración del bloqueo. Casos AC5-005 y AC5-011.
- Commits de `main` citados:
  - `283a6c6` (PR #16), `b7b9a84` (#25), `73fdaab` (#29), `78208b6` (#27), `124ae67` (#28);
  - `f6ba198` (#19), `dc057b4` (#23), `09db5d1` (#34), `2865189` (#42), `8d11c4c` (#43);
  - `da01bef` (#44), `29a9106` (#45), `48375c8` (#46), `e61af05` (#49), `2aa7fc9` (#51);
  - `d7a12ff` (#54), `0190b2b` (#55), `9d2b77c` (#57), `7770bef` (#65), `d9c19fc` (#66).
- Herramienta: `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`); commit `c7d06e8` (quita la exclusión de `sin_passed`).
