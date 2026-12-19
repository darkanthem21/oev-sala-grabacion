# Conclusiones del cruce: informe US-08 (d9c19fc) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-19 |
| Rama | `fix/casos-prueba` (sobre `main` en `d9c19fc`) |
| Informe analizado | `docs/tests/informe_us-08_d9c19fc.md` (32 tests, 62 commits, salud global 95/100, 0 omitidos) |
| Datos crudos | `docs/tests/1-us-08.csv` (8 243 líneas con la cabecera, 20 columnas) |
| Casos documentados | `docs/tests/us-08-gestion-de-roles-y-usuarios.md` (6 criterios, 32 casos) |
| Implementación de las pruebas | `src/personas/tests/test_gestion_de_usuarios.py` (32 funciones) |
| Código revisado (solo lectura) | `src/personas/models.py` (`Usuario.save`, `es_administrador`, `tiene_rol`, `impedir_quedar_sin_administrador`, señal `m2m_changed`), `src/personas/services.py`, `src/personas/forms.py` (`UsuarioForm`), `src/personas/views.py`, `src/personas/permisos.py`, `src/personas/admin.py`, `src/oev/settings.py`, `src/conftest.py`, `src/utiles_pruebas.py`, `pytest.ini` |
| Decisiones revisadas | `docs/adr/adr-us-08-gestion-de-roles-y-usuarios.md` (ADR-08-01 y ADR-08-02), `docs/adr/adr-general.md` (ADR-G-01, G-10, G-12) |
| Motor de salud revisado | repositorio `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`) y `config.json` |

Este documento es la única salida del análisis. No modifica el `.md` de la historia, el `.py`, el CSV, los ADR ni el informe de la herramienta. Por eso no usa el formato de los documentos de pruebas: lo que aquí se propone cambiar en esos archivos queda como recomendación.

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-15)
5. Defectos reales (D-1 y D-2) y observaciones reales menores (R-1 a R-3)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque cada uno puede ser falso por su cuenta:

- **Resultado** (PASSED, FAILED, ERROR o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-08? Un **falso positivo de salud** es una métrica baja que no se debe a US-08: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición. En US-08 aparece también el caso inverso: una salud de 100 que esconde un costo real (C-13).

Veredictos usados:

| Veredicto | Significado |
| --- | --- |
| **Sano** | Resultado real y salud real (100 o casi), sin costos escondidos. |
| **Resultado real, salud 100 por construcción** | El test prueba lo que dice y la salud es 100, pero hay un salto real de consultas que no se ve solo porque cae en la mitad de la ventana y la mediana lo absorbe (C-13). Veredicto nuevo de este informe. |
| **Resultado real, salud FP** | El test prueba lo que dice, pero la salud baja por causas ajenas a US-08. |
| **Defecto real** | El defecto se confirmó por una segunda vía fuera de pytest (protocolo 7.4). En US-08 los dos defectos están en caminos que el test no recorre: **el test pasa**. Lo admite el protocolo 9.2 ("pasa pero se comprobó un problema por otra vía"). |
| **No implementado** | Test en `skip` en todos los commits. En US-08 no hay ninguno. |
| **Posible FP del resultado** | El test pasa, pero su oráculo es débil o no puede fallar. |

Supuestos de este informe, tomados porque el encargo no los resuelve:

- **S-1.** Un test que pasa y cuyo criterio se incumple por un camino que el test no recorre lleva el veredicto **Defecto real**, no "Posible FP del resultado". Su resultado no es falso: lo que afirma se cumple. El defecto está en el alcance.
- **S-2.** "Salud 100 por construcción" se separa de "Sano" para que el salto escondido no se pierda. Los 6 tests de esa categoría tienen la salud bien calculada según las reglas de la herramienta.
- **S-3.** Las reproducciones usan el árbol de trabajo en `d9c19fc`. El código de `src/` es idéntico al de ese commit: solo difieren los tests, `utiles_pruebas.py` y un README.

Las causas que se repiten se explican una vez en la sección 4 (C-n) y cada test las cita con sus propias cifras. Los códigos R, X, V y FP son los del protocolo QA, sección 7.1.

---

## 2. Resumen

1. **Los 32 tests pasan en el último commit y en P1.** 30 pasan en los 17 commits desde que US-08 llegó a `main` en `2aa7fc9` (PR #51). AC4-004 y AC5-006 pasan desde `fe9d8f1` (PR #58), en 9 commits. Los 45 commits anteriores dan ERROR en todos los tests porque la funcionalidad no existía (C-7).
2. **La salud global es 94,9 (informe: 95) con las dos reglas.** No hay tests sin ningún PASSED, así que la regla de la herramienta y la del protocolo coinciden. El cambio `c7d06e8` de `qa-metricas` no afecta a US-08 (C-8).
3. **Ninguna baja de salud de los 9 tests bajo 100 se debe a una regresión del código de US-08.** Se explican por dos causas:
   - la memoria, con tolerancias de 0 a 7 KB y saltos globales del proyecto (C-1);
   - páginas de US-02, US-03 y de bloques por área medidas en Ejecución, que crecen en `d7a12ff` (+1) y `7770bef` (+1 a +3) (C-4).
   - Sin memoria y sin esos saltos X demostrados, la salud global es **100,0**.
4. **La salud de 100 esconde costos reales de US-08 (C-13).** `fe9d8f1` suma de +1 a +6 consultas en 7 tests (AC1-001, AC4-005, AC5-002, AC5-004, AC6-003, AC6-005, AC6-006), porque `es_administrador` pasó a consultar el rol. La herramienta no lo ve porque el salto cae en la posición 9 de 17 y la mediana queda en el valor nuevo. Con un solo commit más antes del salto, esas 14 métricas caerían a 0.
5. **Hay dos defectos reales, en caminos que los tests no recorren:**
   - **D-1 (Media):** desde la administración de Django se puede borrar o renombrar el grupo "Administrador" y quedan 0 administradores activos. El criterio AC6 lo prohíbe ("tampoco desde la administración de Django"). Caso AC6-002.
   - **D-2 (Baja):** reactivar una cuenta no limpia el bloqueo acumulado mientras estaba desactivada. El panel dice "Puede volver a entrar con su contraseña" y la puerta la rechaza hasta 15 minutos. Caso AC4-001.
6. **Hay tres observaciones reales menores (Baja):**
   - R-1: la regla del último administrador se revisa al guardar cualquier cuenta inactiva, incluido cada ingreso fallido de una cuenta desactivada;
   - R-2: cada `POST` al panel de una cuenta arma un formulario que no usa y revisa dos veces el correo único;
   - R-3: el historial de validación consulta dos veces `es_administrador` en la misma petición.
7. **Un test tiene riesgo de falso positivo del resultado:** en AC4-004 la parte de sanciones solo afirma `200`, y la página responde `200` también a una cuenta sin historial (E2). Otros oráculos débiles no cambian el veredicto: AC5-002 salta con `continue` la pantalla que antes fallaba, AC5-004 acepta cualquier `/entrar/` y AC1-002 no mira el contenido del correo.
8. **Riesgo operativo confirmado (C-10):** ejecutar pytest reescribe el CSV. En la copia del scratchpad, P1 dejó `1-us-08.csv` con 96 filas de 19 columnas y `git_version` vacío. El repositorio no se tocó: `sha256sum -c` dio OK en los 28 archivos.

---

## 3. Método y pruebas realizadas

Todas las ejecuciones se hicieron fuera del repositorio:

- en una copia hecha con `rsync`, sin `.git` ni `.venv`;
- en árboles extraídos con `git archive`;
- siempre con `DB_ENGINE=sqlite3`.

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación del motor de salud de `qa-metricas` sobre el CSV: `scoreMetric`, `toleranciaRuido`, `min_especial`, promedio de 10 métricas, duplicadas absolutas y redondeo `Math.round` de JavaScript | **32 de 32** tests dan la misma salud que el informe; la global da 94,906 (informe: 95). Hay que imitar el redondeo de JavaScript (0,5 hacia arriba): con el `round` de Python AC1-003 da 64 en vez de 65. Con la misma corrección, US-01 también da 51 de 51 (su AC4-009 ya no difiere). |
| M2 | Serie por commit de cada métrica y commits donde cambia (protocolo 13.2) | Hay saltos de conteo solo en `d7a12ff`, `fe9d8f1`, `287be7d` y `7770bef`. Los cuatro se atribuyen por petición en E12. |
| M3 | Tramos de resultado por commit con el mensaje de error (protocolo 13.3) | 45 commits en ERROR, AC4-004 con dos tramos de fallo y AC5-006 con uno (C-7). |
| M4 | Ruido de memoria sobre código idéntico: 164 pares de muestra real y muestra copiada del mismo commit | Mediana 0,51 KB, p90 2,05 KB, máximo 7,17 KB en `peak` y 8,19 KB en `final`; 80 pares exactamente iguales. La memoria se mide en 1 sola repetición real en los 528 grupos (test, commit) PASSED (C-1, C-5). |
| M5 | Lectura de las 32 funciones, de los 32 casos del `.md`, de los ADR y del código de `main`; comprobación 13.1 de correspondencia 1 a 1 | "32 casos revisados, 0 problema(s)". Las observaciones de oráculo, alcance y fase están en la sección 6. |
| E1a | Script Django: un superusuario borra el grupo "Administrador" con `GET` y `POST /admin/auth/group/<id>/delete/` | `GET` 200, `POST` 302. Quedan **0 administradores activos**. La ex administradora recibe `302` a `/configuracion/entrar/` al abrir `/configuracion/usuarios/`. |
| E1b | Mismo script: renombrar el grupo a "Jefatura" con `POST /admin/auth/group/<id>/change/` | 302. El grupo se llama "Jefatura" y quedan **0 administradores activos**. |
| E1c | Con el grupo "Validador" borrado, crear desde el panel una cuenta con el rol Validador | El aviso dice "Creaste la cuenta de Vera Prueba…", pero la cuenta queda con `roles: []`. |
| E1d | Control: quitar los grupos a la última administradora y desactivarla desde el formulario de `/admin/personas/usuario/<id>/change/` | En los dos casos responde "No se guardó nada: Tiene que quedar al menos un administrador activo." La regla sí se cumple por el formulario de usuario. |
| E2 | Historial y sanciones de AC4-004 con distintos estados de la solicitud | Sin solicitud, o con una pendiente, "#1" y "Rosa Prueba" no aparecen en el historial. Con la solicitud resuelta, sí: ese oráculo puede fallar. `sanciones_de` responde `200` para Rosa y también para una cuenta sin ningún historial: ese oráculo no puede fallar. |
| E3 | Una cuenta desactivada recibe 5 intentos con la clave correcta; luego el panel la reactiva y entra por `/solicitante/entrar/` | Los intentos fijan `bloqueado_hasta`. El panel avisa "Reactivaste la cuenta de Rosa Prueba. Puede volver a entrar con su contraseña.", pero el ingreso con la clave correcta responde `200` sin `HX-Redirect`, con el error genérico (bloqueo de hasta 15 minutos). |
| E4 | Un ingreso fallido de una cuenta desactivada y uno de una activa, con registro de consultas | Inactiva: 8 consultas, una es la de administradores activos de `impedir_quedar_sin_administrador` (`select_for_update`; SQLite omite `FOR UPDATE`). Activa: 7. |
| E5 | `POST` de desactivar, reactivar y guardar a `/configuracion/usuarios/<id>/` con registro de consultas | La vista arma `UsuarioForm(instance=cuenta)` antes de mirar la acción: 2 consultas (superusuario) o 3 (otro administrador) que no se usan. Guardar arma dos formularios. El correo se revisa con `clean_email` (`iexact`) y con `validate_unique` (exacto), 1 consulta más. Totales con superusuario: desactivar 20, reactivar 19, guardar 29. |
| E6 | Un administrador que no es superusuario intenta desactivar a otro administrador | Aviso "Solo el superusuario cambia la cuenta de otro administrador." y la cuenta sigue activa. Ningún caso cubre ese camino. |
| E7 | `GET` de cuenta nueva y del historial con registro de cursores | La cuenta nueva usa 1 iterador por bloques (`ModelChoiceIterator`) y el historial del administrador, 2. En PostgreSQL esos iteradores son cursores de servidor y Django registra `DECLARE … CURSOR FOR SELECT`, que entra en `consultas_db` pero no en la lectura (C-14). |
| E8 | AC2-004 con trazas en `services.guardar_usuario` | El guardado entra en la rama del `IntegrityError` y termina en `ValidationError {'email': ['Ya hay una cuenta con ese correo.']}`. |
| E9 | Las acciones de AC5-004, con el destino exacto de cada redirección | Check-out con "codigo-falso": apoyo recibe `404` y solicitante `302` a `/apoyo/entrar/?next=…`, así que el `302` viene de la revisión del rol. El solicitante va a `/validacion/entrar/` en `resolver_solicitud` y a `/configuracion/entrar/` en `panel_reglas`. |
| E10 | Contenido del correo de bienvenida de AC1-002 | Contiene `http://localhost:8000/clave/<uid>/<token>/` y el enlace a la puerta. |
| E11 | Composición de las 22 consultas de AC6-001 | 7 lecturas y 15 marcadores: 5 `SAVEPOINT`, 5 `ROLLBACK TO` y 5 `RELEASE`. |
| E12a | Contador de consultas por petición (script propio) en los árboles de `561bba1` (anterior) y `d7a12ff` | `d7a12ff` (US-02, PR #54) suma 1 consulta a `GET /solicitar/`, que pasa de 21 a 22. |
| E12b | Mismo contador antes y después de `fe9d8f1` | `es_administrador` y `puede_validar` pasan a llamar a `tiene_rol(ADMINISTRADOR)`. Suma +1 por petición de superusuario. El historial del validador pasa de 6 a 8 consultas, con tres `SELECT 1 … auth_group`, dos de ellas el mismo `es_administrador`. El historial del administrador pasa de `302` a `200` (de 3 a 7 consultas). |
| E12c | Mismo contador antes y después de `287be7d` | `sanciones_de` agrega `persona.tiene_rol(SOLICITANTE)` y pasa de 8 a 9 consultas. |
| E12d | Mismo contador antes y después de `7770bef` | +1 en `/solicitar/` (22 a 23), en `/validador/` (12 a 13) y en `/configuracion/bloques/` (6 a 7). |
| E13 | Colección de la suite actual en árboles antiguos (`e61af05`, `283a6c6`) y variante con importaciones tolerantes | En `e61af05` falla `cannot import name 'UsuarioForm'`; en `283a6c6` falla ya `import personas.services`. Con importaciones tolerantes en `e61af05`, solo AC4-002, AC5-004 y AC5-005 pasarían; los otros 29 fallan porque la funcionalidad no existe. |
| P1 | `pytest -m us08` tres veces en la copia del scratchpad | Las 3 veces pasan los 32 (10,50 s, 9,57 s y 9,29 s; 285 deseleccionados). Coincide con la última columna del informe (5/5). `consultas_db` es idéntico al del informe en `d9c19fc` en los 32 tests. La lectura sale 1 o 2 mayor en 16 tests (E7). |

Hipótesis heredadas del análisis de US-01, verificadas con datos de US-08 (no por analogía):

| Hipótesis de US-01 | Con datos de US-08 |
| --- | --- |
| C-1, memoria con tolerancia más estrecha que el ruido | Se confirma: la tolerancia va de 0 a 6,98 KB (`peak`) y de 0 a 7,51 KB (`final`). Es 0 en AC2-004 y AC6-001 (`peak`) y en AC1-006, AC2-004, AC4-002 y AC6-001 (`final`). El ruido llega a 8,19 KB (M4). |
| C-2, conteos sin tolerancia y `min_especial` | Los conteos tienen tolerancia 0 en los 32 tests. `min_especial` actúa en la memoria (17 tests en `peak`, 18 en `final`), pero en ningún conteo: ningún conteo de US-08 baja. |
| C-3, `SAVEPOINT` de US-08 contados | Existen (E11), pero aquí son código de la propia historia (V). Son constantes desde `2aa7fc9`: no cambian ninguna salud. |
| C-4, páginas de otras historias en Ejecución | Se confirma en AC1-003, AC3-004, AC5-001 y AC5-003 (E12a, E12d). |
| C-5, muestras copiadas | 164 grupos tienen 3 repeticiones: 2 reales y 1 copiada. |
| C-6, fechas de ejecución | Se confirma con matices: en los 17 commits ejecutados la fecha es de ejecución; en los 45 en ERROR, del commit. |
| C-7, tramos anacrónicos | Un anacronismo (AC4-004 con `sanciones_de`); el resto son ERROR por ausencia de la historia, un defecto de la época y un cambio de requisito. |
| C-8, exclusión de `sin_passed` | Sin efecto: no hay tests sin PASSED. |
| C-9, etiquetas del campo 8 | Sin etiquetas en el `.md`, y es coherente: ningún test califica para `sin_db` ni `sin_passed`. |
| C-10, borrado del historial | Se confirma (P1). |
| C-11, lecturas de verificación en Ejecución | Se confirma en 13 tests. |
| C-12, duplicadas entre peticiones | Se confirma, y hay una duplicada real dentro de una petición (R-3). |
| R-1 de US-01 (doble `Parametros`) | No aplica a US-08. La lectura extra que US-01 vio en su AC4-007 sí es de US-08 (R-1 de este informe, E4). |

Límites del método:

- Las reproducciones usan SQLite y la herramienta PostgreSQL. Los totales de `consultas_db` coinciden en los 32 tests. La lectura difiere por los cursores de servidor (C-14), y `FOR UPDATE` no existe en SQLite.
- No se pudo probar concurrencia real: haría falta PostgreSQL y hilos (ADR-G-12), y el encargo no permite PostgreSQL. AC6-004 y AC2-004 quedan con ese límite.
- La memoria no se reproduce con la precisión que usa la herramienta, porque su propio ruido supera la tolerancia (C-1).

---

## 4. Causas transversales

### C-1. Tolerancia de memoria más estrecha que el ruido (FP)

- **Qué pasa:** `toleranciaRuido` usa para la memoria min(0,1 MB, 2σ), con σ estimada de las diferencias entre commits consecutivos. En US-08 resulta de 0 a 7,5 KB, y de 0 en 4 tests.
- **Ruido medido (M4):** sobre código idéntico la memoria varía 0,51 KB de mediana, 2,05 KB en el p90 y hasta 8,19 KB.
- **Una sola muestra:** la memoria se mide en 1 repetición real por commit en los 528 grupos PASSED.
- **Saltos globales que afectan a muchos tests a la vez** (mediana por test):

| Commit | Qué es | Tests afectados | Salto típico | Clasificación |
| --- | --- | --- | --- | --- |
| `be6edc7` | cerrar sesión por puerta (PR #52) | 20 | +5,1 KB | X |
| `561bba1` | US-12 historial de sanciones (PR #53) | 12 | +4,1 KB | X |
| `d7a12ff` | US-02 publicar solicitantes (PR #54) | 5 | +2 KB | X |
| `72ac1e6` | US-20 formulario de check-out (PR #50) | 10 | +3,1 KB | X |
| `0190b2b` | auditoría de interfaz (PR #55) | 20 | +8,2 KB (hasta +23,6) | X |
| `725d165` | limpieza del repositorio (PR #56) | 7 | −3,1 KB | X |
| `9d2b77c` | producción: whitenoise y `settings.py` (PR #57) | 26 | −43,5 KB de mediana: de −33 a −50 KB en los 22 tests que dibujan HTML, de +4 a +17 KB en los que solo redirigen | X, global |
| `fe9d8f1` | primer administrador (PR #58) | 13 | +3,1 KB (AC5-002 +500 KB) | V |
| `7770bef` | bloques por área (PR #65) | 4 | `peak` +96 a +246 KB: AC1-003 +167, AC3-004 +96, AC5-001 +246, AC5-003 +169 | X (ver C-4) |

- **Efecto de `9d2b77c`:** la bajada global de unos 40 KB fija `min_especial` en el mínimo nuevo para muchos tests, así que cualquier subida posterior de pocos KB se castiga contra ese mínimo.
- **Qué hacer:**
  - en la herramienta, un piso de tolerancia de memoria no menor a 8 KB (o un 2 % relativo);
  - medir la memoria en las 5 repeticiones y tomar la mediana;
  - restar la línea base con un test de control vacío por commit.
- **Para descartar con certeza** que un salto es de US-08, filtrar la instantánea de `tracemalloc` por archivo (`Snapshot.filter_traces` sobre `src/personas/`).
- **¿Se descarta con certeza hoy?** Que los saltos de la tabla son globales o de otras historias, sí: aparecen a la vez en decenas de tests, en commits que no tocan `personas`, salvo `fe9d8f1`. Que no haya además un aumento pequeño propio de US-08 escondido en el ruido, no: con una muestra y sin filtro por archivo no se puede afirmar.

### C-2. Conteos sin tolerancia (FP)

- **Qué pasa:** los conteos no tienen `PISO`, así que su tolerancia es 0 y +1 consulta deja la métrica en 0 (protocolo 7.2). Lo muestran AC3-004 (59 frente a 58) y AC1-003 (78 frente a 76).
- **`min_especial` en US-08:** solo actúa en la memoria. Ningún conteo baja en la ventana de 17 commits, así que el objetivo de los conteos es siempre la mediana.
- **Qué hacer:** dar a los conteos una tolerancia mínima de 1 consulta o del 5 %, y no usar `min_especial` en conteos.
- **¿Se descarta con certeza?** Sí, con la serie (M2) y la atribución por petición (E12).

### C-3. `SAVEPOINT`, `RELEASE` y `ROLLBACK TO` contados como consultas (V, constante)

- **Qué pasa:** `Usuario.save`, `services.guardar_usuario` y `cambiar_estado_de_cuenta` corren en `transaction.atomic`, y cada uno agrega marcadores dentro de la transacción del test. `conftest.py` los suma a `consultas_db`.
- **Aquí son código de US-08:** la regla del último administrador necesita la transacción (V).
- **Peso:** AC6-001 tiene 22 consultas, 15 de ellas marcadores (E11). AC2-004 tiene 16 con 2 lecturas y 3 escrituras, y AC6-004 tiene 29 con 14 lecturas y 2 escrituras.
- **Efecto en la salud:** ninguno. Son constantes desde `2aa7fc9` y el escenario con `consultas_db` = lectura + escritura da lo mismo que sin ese cambio (sección 7). Solo inflan los valores absolutos.
- **Qué hacer:** contarlos aparte en `conftest.py`, como recomendó el análisis de US-01.
- **¿Se descarta con certeza?** Sí.

### C-4. Páginas de otras historias medidas en Ejecución (X)

- **Qué pasa:** AC1-003, AC3-004, AC5-001 y AC5-003 abren en Ejecución `/solicitar/`, `/validador/`, `/configuracion/bloques/` y otras pantallas de US-02, US-03 y de bloques por área.
- **Commits con saltos** (E12a, E12d):
  - `d7a12ff` (US-02): +1 en `/solicitar/`;
  - `7770bef` (bloques por área): +1 en `/solicitar/`, `/validador/` y `/configuracion/bloques/`, y de +96 a +246 KB de memoria.
- **No siempre se puede mover:** en AC3-004, AC5-001 y AC5-003 la petición a esas pantallas es la acción que se prueba (el acceso según el rol). Su costo X es inevitable mientras se mida la pantalla completa. En AC1-003 la parte de acceso repite lo que ya prueba AC5-003.
- **Qué hacer:**
  - en AC1-003, quitar las dos `GET` (las cubre AC5-003) o llevarlas a Verificación;
  - en los otros tres, aceptar el X y anotarlo en las Notas del caso, o pedir a la herramienta una lista de commits que no tocan la historia, para no castigar sus saltos.
- **¿Se descarta con certeza?** Sí: sin esos saltos los cuatro tests quedan en 100 sin memoria (sección 7).

### C-5. Muestras copiadas (FP)

- **Qué pasa:** en 164 grupos (test, commit) el runner ejecuta 2 repeticiones y copia una fila ("Muestra copiada de …"). La memoria de esos commits es la mediana entre el valor real y el copiado.
- **Efecto:** suaviza la serie y baja la σ, lo que estrecha la tolerancia de C-1. No inventa saltos: la copia y la muestra real coinciden exactamente en 80 de los 164 pares.
- **Qué hacer:** excluir las filas copiadas del cálculo de σ y de la mediana de memoria.
- **¿Se descarta con certeza?** Sí: las filas se identifican por el mensaje.

### C-6. Fechas mezcladas (FP de trazabilidad)

- **Qué pasa:** el informe muestra dos clases de fecha en la misma columna:
  - en los 45 commits en ERROR, la fecha del commit;
  - en los 17 ejecutados, la de ejecución, del 2026-12-18 entre las 23:24 y las 23:47.
- **Ejemplos:**
  - `2aa7fc9` es del 2026-11-09 10:21 y el informe dice 2026-12-18 23:24:05;
  - `fe9d8f1` es del 2026-11-23;
  - la cabecera dice "Fecha del último commit 2026-12-18 23:47:29", pero `d9c19fc` es del 2026-12-15 17:05:41.
- **Efecto:** no cambia la salud, pero ordena mal en el tiempo los commits más relevantes.
- **Qué hacer:** que la herramienta muestre siempre la fecha del commit (`git log -1 --format=%cs`).

### C-7. Tramos y ventanas (FP)

| Tramo | Resultado | Causa |
| --- | --- | --- |
| `e940d8f`, `f357707` | ERROR en los 32 (320 filas) | `ImportError: No module named 'oev.settings'` |
| Los otros 43 commits hasta `e61af05` | ERROR en los 32 | Error de colección. La causa real (E13) es `cannot import name 'UsuarioForm'`: US-08 no existía |
| `2aa7fc9` en adelante (17 commits) | PASSED en 30 | Llegada de US-08 (PR #51) |
| AC4-004 en `2aa7fc9` y `be6edc7` | FAILED | `NoReverseMatch: sanciones_de`: la ruta llega con US-12 en `561bba1` (anacronismo) |
| AC4-004 de `561bba1` a `9d2b77c` (6 commits) | FAILED | `assert ('#1' in '')`: el administrador sin `is_staff` recibía `302` en el historial de validación. Defecto real de la época, corregido en `fe9d8f1` |
| AC5-006 de `2aa7fc9` a `9d2b77c` (8 commits) | FAILED | `AssertionError: panel_bloques`: `is_staff` abría el panel por una regla provisional del código ("is_staff cuenta mientras la cuenta técnica no tenga el rol"). Cambio de requisito en `fe9d8f1` |

- **Efecto:** la salud usa solo filas PASSED, así que los tramos no bajan la salud. Sí dejan dos ventanas: 17 commits (30 tests) y 9 (AC4-004 y AC5-006).
- **Experimento E13:** con importaciones tolerantes en `e61af05`, solo AC4-002, AC5-004 y AC5-005 pasarían, porque prueban puertas y permisos que existían antes. El ERROR de los 45 commits es correcto: no esconde resultados reales.
- **Qué hacer:** nada en la prueba; leer el primer PASSED como inicio de la ventana.

### C-8. La herramienta ya no excluye los tests sin PASSED (sin efecto en US-08)

- **Qué pasa:** el commit `c7d06e8` de `qa-metricas` (2026-12-18, "fix(domain): no excluir de las métricas los tests sin ninguna ejecución PASSED") hace que un test sin PASSED cuente con 0. Eso contradice el protocolo 4.2, 6.4 y 7.3.
- **En US-08:** los 32 tests tienen PASSED, así que la regla de la herramienta y la del protocolo dan la misma global: 94,9.
- **Qué hacer:** lo mismo que en US-01: que el equipo restaure la exclusión o actualice el protocolo.

### C-9. Etiquetas del campo 8 (documental, coherente)

- El `.md` de US-08 no tiene etiquetas en los campos 6, 7 y 8. Es coherente con los datos:
  - ningún test califica para `sin_db`: el mínimo es de 4 consultas en Ejecución (AC1-001, AC1-004);
  - ninguno para `sin_passed`.
- **Qué hacer:** nada.

### C-10. Riesgo de borrar el historial al correr pytest (operativo, confirmado)

- **Qué pasa:** `pytest_sessionfinish` conserva las filas previas solo si el CSV tiene exactamente sus 19 columnas, y el CSV tiene 20 (`qa_observacion`).
- **Confirmación (P1):** en la copia del scratchpad el CSV quedó reemplazado por 96 filas de 19 columnas, con `git_version` vacío porque la copia no tiene `.git`. El CSV del repositorio no se tocó (`sha256sum -c` OK).
- **Qué hacer:** respaldar antes de ejecutar (protocolo 6.3), y que `conftest.py` conserve el historial si sus columnas son un subconjunto de las del archivo.

### C-11. Lecturas de verificación dentro de Ejecución (FP menor, constante)

- **Qué pasa:** 13 tests leen en Ejecución el estado que después verifican: AC1-002, AC1-003, AC3-001, AC3-002, AC3-003, AC4-001 (dos veces), AC4-004, AC5-004, AC6-001, AC6-003, AC6-004, AC6-005 y AC6-006 usan `refresh_from_db`, `Usuario.objects.get/filter` o la lista de administradores activos.
- **Caso aparte, AC1-003:** abre en Ejecución la sesión de la cuenta nueva con `cliente(cuenta)` (`force_login`), que cuesta 17 de sus 78 consultas (4 lecturas, 5 escrituras y 8 marcadores).
- **Efecto:** constante en el historial, no crea saltos, pero infla los valores absolutos.
- **Qué hacer:** guardar en Ejecución solo las respuestas y leer el estado en Verificación. Donde haga falta el valor intermedio (AC4-001, `activa_tras_desactivar`), dejarlo anotado.

### C-12. Duplicadas contadas entre peticiones (FP conocido)

- **Qué pasa:** `consultas_duplicadas` cuenta la misma sentencia hecha en peticiones distintas. Valores en `d9c19fc`:
  - AC4-001: 36; AC5-002: 34;
  - AC5-001 y AC5-003: 22; AC3-003: 21;
  - AC3-004 y AC6-005: 16; AC3-001: 13; AC4-004: 12; AC6-003: 11; AC4-003: 10.
- **Subidas:**
  - en `fe9d8f1`: AC5-001 de 19 a 20, AC5-002 de 32 a 34, AC5-003 de 19 a 21, AC5-004 de 2 a 3, AC6-003 de 10 a 11 y AC6-005 de 13 a 16;
  - en `7770bef`: AC1-003 de 7 a 8, AC5-001 de 20 a 22 y AC5-003 de 21 a 22.
- **Efecto:** la métrica es absoluta y no baja la salud.
- **Hay una duplicada real dentro de una misma petición:** `es_administrador` dos veces en el historial de validación (R-3).

### C-13. Saltos reales escondidos por la mediana (FP inverso de la salud)

- **Qué pasa:** el objetivo de cada métrica es la mediana de los commits PASSED. `fe9d8f1` está en la posición 9 de 17: 8 valores antes y 9 después. La mediana cae en el valor nuevo y el test sigue en 100 aunque sus consultas subieron.
- **Tests afectados por `fe9d8f1`:**
  - AC1-001 +1, AC4-005 +1, AC6-006 +1;
  - AC5-004 +2, AC6-003 +2, AC6-005 +3, AC5-002 +6.
  - AC5-002 también suma +500 KB de memoria en el mismo commit, escondidos igual.
- **Otro caso, en una ventana corta:** AC4-004 tiene 9 commits; el salto de `287be7d` (+1) deja 4 antes y 5 después.
- **Comprobación (M1):** con un commit más antes del salto, `consultas_db` y `consultas_lectura` caen de 100 a 0 en los 7 tests de `fe9d8f1` y en AC4-004. Cada test perdería al menos 20 puntos, y la global unos 5.
- **Clasificación:** el salto es V en su mayor parte (la regla del primer administrador necesita leer el rol). Contiene 1 consulta R por petición del historial (R-3).
- **Qué hacer:**
  - en la herramienta, detectar escalones persistentes y fijar el objetivo en el valor anterior, o mostrar el salto aunque la puntuación sea 100;
  - en la auditoría, revisar la serie M2 de todos los tests, también de los que tienen 100.
- **¿Se descarta con certeza?** Que el salto existe y su causa, sí (E12b). Que la salud 100 lo refleje, no: es 100 por la posición del commit, no porque no haya costo.

### C-14. Cursores de servidor contados fuera de la lectura en PostgreSQL (FP de clasificación)

- **Qué pasa:** con psycopg 3, `.iterator()` (que usa `ModelChoiceIterator` para las casillas de roles y áreas) abre un cursor de servidor. Django registra `DECLARE … CURSOR FOR SELECT …`, que no empieza con `SELECT`. `conftest.py` lo suma a `consultas_db`, pero no a `consultas_lectura`.
- **Efecto medido:**
  - en P1 (SQLite) los 32 totales coinciden con el informe;
  - la lectura sale 1 o 2 mayor en 16 tests (AC1-001, AC1-004, AC1-005, AC2-001, AC2-002, AC2-003, AC3-002, AC3-003, AC4-001, AC4-004, AC5-001, AC5-002, AC5-003, AC6-003, AC6-005, AC6-006);
  - en AC1-001, las 4 consultas son 3 lecturas, 0 escrituras y 1 `DECLARE`; no son marcadores de transacción.
- **Consecuencias:**
  - "`consultas_db` − lectura − escritura = marcadores" no vale en PostgreSQL;
  - un cambio que reemplace el iterador por una lista subiría la lectura sin costo real.
- **Qué hacer:** en `conftest.py`, clasificar como lectura las sentencias `DECLARE … CURSOR … FOR SELECT`.
- **¿Se descarta con certeza?** Sí (E7 y la fuente de psycopg, `_server_cursor_base.py`, `_make_declare_statement`).

### C-15. Desfases documentales (documental)

- **El código cita criterios que el `.md` no tiene:** AC7 a AC11 de US-08, por ejemplo la carga masiva (AC8 y AC9), `CambioUsuario` (AC10), la cuenta técnica (AC11) y el ícono (AC7). El `.md` tiene 6 criterios: la carga masiva y el reenvío del correo no tienen caso.
- **El marcador de `pytest.ini`** describe `us08` como "Pruebas de la Historia de Usuario US-08 (Ir al panel)": el paréntesis no corresponde a la historia.
- **ADR-G-01** dice que US-08 AC4-002 está "marcado `decision_pendiente`". `5027214` quitó la marca, y el CSV se midió después.
- **La nota de AC6-006** dice "Regla vigente mientras se discute el AC6", pero ADR-08-01 está Aceptado.
- **Qué hacer:** actualizar ADR-G-01 y la nota de AC6-006. Pedir al equipo que diga si AC7 a AC11 forman parte de la historia y, si es así, agregarlos con casos.

---

## 5. Defectos reales y observaciones reales menores

### D-1. El rol de administrador se puede borrar o renombrar desde la administración de Django (Media). Caso AC6-002

- **Criterio:** AC6 dice "el sistema no debe permitir desactivar el último ni quitarle el rol, tampoco desde la administración de Django".
- **Causa en `main`:** la regla se sostiene en `Usuario.save` y en una señal `m2m_changed` (`pre_remove` y `pre_clear`, en los dos sentidos). `admin.py` no toca el registro por defecto de `Group`, así que hay dos caminos que no pasan por esa señal:
  - borrar el grupo elimina sus filas de la tabla intermedia en cascada, sin `m2m_changed`;
  - renombrarlo deja de cumplir `groups__name=Rol.ADMINISTRADOR`.
- **Confirmación (7.4):**
  - E1a: borrar el grupo deja 0 administradores activos y el panel echa a la ex administradora;
  - E1b: renombrarlo, también;
  - E1c: efecto colateral de borrar un grupo de rol. El panel crea la cuenta sin ese rol y avisa que la creó;
  - E1d: control. El formulario de usuario de `/admin/` sí frena el retiro y la desactivación.
- **Por qué el test no lo ve:** AC6-002 prueba `admin.groups.remove`, `admin.groups.clear` y `grupo.user_set.remove`, los tres caminos de la señal. Pasa con razón, pero no recorre el borrado ni el cambio de nombre del grupo.
- **Por qué es Media y no Alta:**
  - el camino solo lo tiene el superusuario, y se repara creando de nuevo el grupo y asignándolo;
  - no expone datos;
  - el flujo principal del criterio (desactivar y quitar el rol) funciona.
  - Si el equipo considera pérdida de datos la pérdida de las membresías del rol, debería subir a Alta.
- **Qué hacer:**
  - **Desarrollo:** impedir el borrado y el cambio de nombre de los grupos de `Rol`, con un `GroupAdmin` propio de solo lectura o con señales `pre_delete`/`pre_save` sobre `Group`.
  - **QA:** agregar un caso en AC6 que borre y renombre el grupo por `/admin/auth/group/`.

### D-2. Reactivar no limpia el bloqueo acumulado mientras la cuenta estaba desactivada (Baja). Caso AC4-001

- **Causa en `main`:** `services.cambiar_estado_de_cuenta` solo cambia `is_active`. Los intentos fallidos de una cuenta desactivada se cuentan igual (US-01 AC4-007) y pueden fijar `bloqueado_hasta`.
- **Confirmación (7.4):** E3. Tras 5 intentos con la clave correcta mientras estaba desactivada, la reactivación avisa "Puede volver a entrar con su contraseña." y la puerta responde el error genérico hasta que vence el bloqueo.
- **Por qué el test no lo ve:** AC4-001 reactiva una cuenta sin intentos fallidos.
- **Por qué es Baja:** es un defecto de usabilidad sin riesgo: el bloqueo vence solo a los 15 minutos (ADR-G-16) y no abre ningún acceso. El aviso del panel es falso durante ese plazo.
- **Qué hacer:**
  - **Desarrollo:** al reactivar, poner `intentos_fallidos = 0` y `bloqueado_hasta = None`, o cambiar el aviso.
  - **Equipo:** decidir si una cuenta desactivada debe acumular intentos. Es la misma pregunta que dejó abierta el análisis de US-01 en su AC4-007.
  - **QA:** agregar la variante con intentos previos en AC4-001.

### R-1. La regla del último administrador se revisa en cada guardado de una cuenta inactiva (Baja)

- **Causa:** `Usuario.save` llama a `impedir_quedar_sin_administrador` para toda cuenta inactiva con `pk`, sea administradora o no. Cada ingreso fallido de una cuenta desactivada guarda el contador, así que hace un `SELECT … FOR UPDATE` sobre los administradores activos.
- **Evidencia:** E4, 8 consultas frente a 7. Es la lectura extra que vio el análisis de US-01 en su AC4-007.
- **Efecto en la salud de US-08:** ninguno. AC4-002 la paga desde `2aa7fc9`, de forma constante.
- **Qué hacer:** revisar la regla solo si la cuenta tiene el rol de administrador y su estado cambia.

### R-2. Formulario descartado y doble revisión del correo en cada `POST` al panel de una cuenta (Baja)

- **Causa:** la vista `usuario` arma `UsuarioForm(instance=cuenta)` antes de mirar la acción, y lo descarta en los `POST`. Además, `clean_email` (`iexact`) y `validate_unique` del modelo (exacto) revisan los dos el correo.
- **Evidencia:** E5. Se desperdician 2 consultas (superusuario) o 3 (otro administrador) por `POST`, y 1 más por la segunda revisión del correo.
- **Tests que lo pagan:** de forma constante, AC3-001 a AC3-005, AC4-001, AC4-003, AC4-004, AC6-003, AC6-005 y AC6-006.
- **Efecto en la salud:** ninguno, porque es constante.
- **Qué hacer:** armar el formulario de lectura solo en el `GET` y excluir `email` de `validate_unique`, ya que `clean_email` lo cubre sin distinguir mayúsculas.

### R-3. `es_administrador` se consulta dos veces por petición en el historial de validación (Baja)

- **Causa:** `puede_validar` y `_envoltorio_validacion` llaman los dos a `es_administrador`, y `tiene_rol` no guarda el resultado.
- **Evidencia:** E12b. El historial del validador pasa de 6 a 8 consultas en `fe9d8f1`, con dos `SELECT 1 … auth_group` idénticos. De las +2 que ese commit suma a AC5-001 y AC5-003, 1 es V y 1 es R.
- **Efecto en la salud:** ninguno, por C-13.
- **Qué hacer:** que `puede_validar` resuelva los dos roles en una consulta, o guardar los roles de la cuenta durante la petición.

---

## 6. Análisis test por test

Formato de cada test:

- **Salud** del informe y métricas bajo 100 (puntaje).
- **Resultado:** cuándo pasa.
- **Veredicto.**
- **Por qué.**
- **Observaciones de la prueba.**
- **Qué hacer.**
- **¿Se descarta con certeza?**

### AC1: Creación de usuarios con uno o más roles

#### Caso AC1-001 · Presencia, semántica y accesibilidad del formulario

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`. Antes, ERROR (C-7).
- **Veredicto:** Resultado real, salud 100 por construcción (C-13).
- **Por qué:** el `GET` del superusuario pasa de 3 a 4 consultas en `fe9d8f1` (de 2 a 3 lecturas): `es_administrador` ahora consulta el rol en vez de mirar `is_staff` (E12b). Es un costo V de la regla del primer administrador. Sigue en 100 solo porque el salto queda con 8 commits antes y 9 después. La memoria es estable en 0,559 MB.
- **Observaciones de la prueba:**
  - el oráculo de roles es `sorted(Rol.values)`, una constante del código (protocolo 5.3); conviene escribir los cuatro valores como literales;
  - las etiquetas se indexan por su primera palabra, así que "Correo electrónico" y "Correo" darían lo mismo;
  - el caso dice "marca como obligatorios los datos exigidos", y el grupo de roles no tiene `required` ni `aria-required`; el test no lo afirma (`e_form`);
  - el `apellido` no se revisa.
- **Qué hacer:** reemplazar `Rol.values` por literales y afirmar que el grupo de roles indica que es obligatorio (texto o `aria-required`), o anotar que esa validación es solo del servidor.
- **¿Se descarta con certeza?** El resultado, sí. La salud 100, no: el salto de `fe9d8f1` es real (C-13).

#### Caso AC1-002 · Creación de un usuario con un rol

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Sano.
- **Por qué:** 33 consultas, 23 lecturas, 4 escrituras y 3 duplicadas, iguales en los 17 commits. El oráculo literal del aviso, la cuenta activa, el rol exacto y el destinatario del correo prueban el flujo principal. `fe9d8f1` no lo cambia porque quien crea es un administrador sin superusuario y la vista ya consultaba su rol.
- **Observaciones de la prueba:**
  - solo se afirma el destinatario (`m.to`); E10 muestra que el correo lleva el enlace `/clave/<uid>/<token>/`, que es lo que el criterio pide ("recibe un correo para crearla");
  - `Usuario.objects.filter(...).first()` está en Ejecución (C-11);
  - ADR-08-02 (Aceptado) confirma el supuesto del correo de bienvenida.
- **Qué hacer:** afirmar que el cuerpo del correo contiene un enlace `/clave/<uid>/<token>/` válido para esa cuenta (que `default_token_generator.check_token` lo acepte) y llevar la consulta de la cuenta a Verificación.
- **¿Se descarta con certeza?** Que la cuenta se crea con su rol, sí. Que el correo sirve para crear la contraseña no lo prueba este test, aunque E10 lo confirmó.

#### Caso AC1-003 · Creación de un usuario con varios roles

- **Salud:** 65. Bajo 100:
  - `consultas_db` 0 (78 frente a 76);
  - `consultas_lectura` 0 (49 frente a 47);
  - `memoria_peak_mb` 1 (`min_especial` 1,637 frente a 1,799 MB);
  - `memoria_final_mb` 44.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - las consultas suben de 75 a 76 en `d7a12ff` (US-02: `/solicitar/` de 21 a 22, E12a) y de 76 a 78 en `7770bef` (bloques por área: `/solicitar/` y `/validador/` +1 cada una, E12d); los dos son X;
  - la memoria `peak` sube 167 KB en `7770bef`, por las mismas pantallas;
  - el `POST` de creación, que es lo que prueba US-08, no cambia en la ventana;
  - sin memoria y sin esos saltos el test da 100 (sección 7).
- **Observaciones de la prueba:**
  - la sesión de la cuenta nueva se abre en Ejecución con `cliente(cuenta)` (`force_login`), que cuesta 17 de las 78 consultas (C-11);
  - la parte "obtiene el acceso de cada uno" repite AC5-003 y mete en el test dos pantallas de otras historias;
  - la cuenta se lee con `Usuario.objects.get` en Ejecución.
- **Qué hacer:** dejar en Ejecución solo el `POST` de creación. Llevar el `force_login` y los dos `GET` a Verificación, o quitarlos y apoyarse en AC5-003.
- **¿Se descarta con certeza?** Sí para las consultas: E12a y E12d ubican cada salto en una pantalla ajena. Para la memoria, el salto de 167 KB coincide con `7770bef` en los 4 tests que abren esas pantallas; el resto queda dentro del ruido (C-1).

#### Caso AC1-004 · Creación sin nombre, sin correo válido o sin rol

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Sano.
- **Por qué:** 4 consultas (3 lecturas y un `DECLARE`, C-14) en los 17 commits. Los tres mensajes literales y el conteo de cuentas antes y después prueban el rechazo sin guardar.
- **Observaciones de la prueba:**
  - el caso pide "indicando cada error junto a su campo", y `_errores_formulario` junta todos los nodos `.error` de la página sin mirar a qué campo pertenecen;
  - los tres errores se provocan en un solo envío: si uno de ellos dejara de mostrarse, el test igual lo detectaría, porque afirma los tres.
- **Qué hacer:** afirmar cada mensaje dentro de la etiqueta o el `fieldset` de su campo.
- **¿Se descarta con certeza?** Sí para el rechazo. La ubicación de cada error junto a su campo, no se prueba.

#### Caso AC1-005 · Rol inexistente o reservado en un envío manipulado

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Sano.
- **Por qué:** 12 consultas (10 lecturas y 2 `DECLARE`) iguales en los 17 commits. Los dos envíos manipulados responden `200` con el formulario y ninguna de las dos cuentas existe después: eso basta para probar que no se asigna el rol.
- **Observaciones de la prueba:**
  - el oráculo de error es solo que exista algún `fieldset.con-error`, sin el texto;
  - en el envío "reservado" el error podría venir de cualquier otra validación del grupo de roles;
  - la regla de quién da el rol de administrador está en ADR-08-01 (Aceptado).
- **Qué hacer:** afirmar el texto del error de roles en cada envío.
- **¿Se descarta con certeza?** Sí: la condición que importa (no se crea la cuenta) se verifica en la base.

#### Caso AC1-006 · Gestión de cuentas restringida al administrador

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Sano.
- **Por qué:** 18 consultas, todas lecturas, en los 17 commits. Las 9 peticiones afirman `302` a `/configuracion/entrar/` y no queda ninguna cuenta "intrusa".
- **Observaciones de la prueba:**
  - el caso pide impedir que vean, creen **o editen** cuentas, y el test no prueba la edición (`GET` y `POST /configuracion/usuarios/<id>/`);
  - no prueba la cuenta de personal de apoyo ni la técnica (`is_staff` sin rol), que es la más cercana a la administración;
  - la tolerancia de `memoria_final_mb` es 0 (C-1), pero el valor no cambió.
- **Qué hacer:** agregar el `GET` y un `POST` a la cuenta de otra persona, y los clientes de apoyo y de la cuenta técnica.
- **¿Se descarta con certeza?** Sí para lo que prueba. La edición por envío directo queda sin cubrir.

### AC2: Correo único en el sistema

#### Caso AC2-001 · Correo ya registrado

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Sano.
- **Por qué:** 5 consultas (4 lecturas y un `DECLARE`) iguales en los 17 commits. El mensaje literal, el conteo de cuentas con ese correo y el nombre "Vera" sin cambios prueban el rechazo.
- **Observaciones de la prueba:** `refresh_from_db` está en Verificación, como corresponde.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?** Sí.

#### Caso AC2-002 · Correo repetido con otra capitalización o con espacios

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Sano.
- **Por qué:** 10 consultas (8 lecturas y 2 `DECLARE`) en los 17 commits. Los dos envíos, en mayúsculas y con espacios, reciben el mensaje de correo en uso, y la cuenta sigue siendo única con `email__iexact`.
- **Observaciones de la prueba:** el comentario y el `.md` dicen "Ambos envíos retornan `200 OK`", pero el `.py` no afirma el código.
- **Qué hacer:** agregar `assert mayusculas.status_code == 200 and espacios.status_code == 200`.
- **¿Se descarta con certeza?** Sí.

#### Caso AC2-003 · Correo de una cuenta desactivada

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Sano.
- **Por qué:** 5 consultas iguales en los 17 commits. El mensaje literal y la lista de cuentas con ese correo prueban que la cuenta desactivada sigue reservando su correo.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?** Sí.

#### Caso AC2-004 · Creaciones simultáneas con el mismo correo

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Sano.
- **Por qué:** 16 consultas (2 lecturas, 3 escrituras y 11 marcadores de transacción, C-3) iguales en los 17 commits. E8 confirma que el guardado entra en la rama del `IntegrityError` y la convierte en el mensaje de correo en uso: el test prueba la red de seguridad que dice probar.
- **Observaciones de la prueba:**
  - la carrera se simula en secuencia, como acepta ADR-G-12 y dice la nota del caso;
  - `assert formulario.is_valid()` está en Setup: es una precondición, pero si falla el error parece del Setup y no del caso;
  - la tolerancia de memoria es 0 en `peak` y `final` (C-1), sin efecto porque el valor no cambió.
- **Qué hacer:** nada obligatorio. Opcional: convertir la precondición en `pytest.fail` con mensaje.
- **¿Se descarta con certeza?** Sí para la rama del `IntegrityError`. La concurrencia real no se prueba (ADR-G-12).

### AC3: Edición de usuarios

#### Caso AC3-001 · Edición de nombre, correo y roles

- **Salud:** 99. Bajo 100: `memoria_final_mb` 92 (0,574 frente a 0,570 MB, con tolerancia de 2,6 KB).
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:** las 46 consultas, 35 lecturas y 5 escrituras no cambian en los 17 commits. La única baja es una diferencia de unos 4 KB en `memoria_final_mb`, menor que el máximo de ruido medido (8,19 KB) y sin commit de US-08 que la explique. El aviso literal y los tres datos guardados prueban el criterio.
- **Observaciones de la prueba:** `cuenta.refresh_from_db()` está en Ejecución (C-11). Paga R-2 de forma constante.
- **Qué hacer:** C-1, y llevar el `refresh_from_db` a Verificación.
- **¿Se descarta con certeza?** Que sea ruido, sí en la práctica: la diferencia está dentro del ruido medido. Con una sola muestra (C-1) no se puede afirmar con certeza.

#### Caso AC3-002 · Edición con datos inválidos

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Sano.
- **Por qué:** 14 consultas (13 lecturas y un `DECLARE`) iguales en los 17 commits. Los tres mensajes literales y los datos sin cambios prueban que la edición aplica las validaciones de la creación.
- **Observaciones de la prueba:** `refresh_from_db` en Ejecución (C-11). Igual que AC1-004, no afirma que cada error esté junto a su campo.
- **Qué hacer:** llevar el `refresh_from_db` a Verificación.
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-003 · Cambio de correo a uno ya en uso

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Sano.
- **Por qué:** 47 consultas (37 lecturas, 3 escrituras, 21 duplicadas entre los dos envíos) iguales en los 17 commits. Usa el correo ajeno con otra capitalización (`VALIDADOR@uach.cl`), lo que prueba también la comparación sin mayúsculas. El segundo envío prueba que conservar el propio correo no es duplicado.
- **Observaciones de la prueba:** `refresh_from_db` en Ejecución (C-11). La doble revisión del correo (R-2) se paga dos veces aquí, de forma constante.
- **Qué hacer:** llevar el `refresh_from_db` a Verificación.
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-004 · Cambio de roles y acceso resultante

- **Salud:** 64. Bajo 100:
  - `consultas_db` 0 (59 frente a 58);
  - `consultas_lectura` 0 (48 frente a 47);
  - `memoria_peak_mb` 1;
  - `memoria_final_mb` 41.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - la única subida de consultas es +1 en `7770bef`: `/validador/` pasa de 12 a 13 por los bloques por área (E12d, X);
  - en el mismo commit la memoria `peak` sube 96 KB;
  - el `POST` de cambio de rol y la redirección del validador no cambian en la ventana;
  - sin memoria y sin ese salto, 100.
- **Observaciones de la prueba:**
  - el primer y el segundo `GET /validador/` son la acción que se prueba (pierde el acceso en su siguiente acción), así que no se pueden llevar a Verificación;
  - la redirección se afirma con la puerta exacta, `/validacion/entrar/`, que es un buen oráculo.
- **Qué hacer:** aceptar el X y anotarlo en las Notas del caso, o medir el acceso con una pantalla de validación más liviana y estable.
- **¿Se descarta con certeza?** Sí para la consulta (E12d). La memoria, como en AC1-003.

#### Caso AC3-005 · Guardado sin cambios

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Sano.
- **Por qué:** 19 consultas, todas lecturas: el guardado sin cambios no escribe nada, que es justo lo que pide el criterio. Iguales en los 17 commits. El aviso literal y el conteo de `CambioUsuario` lo confirman.
- **Observaciones de la prueba:** el caso dice "no altera la cuenta", y el test no relee la cuenta. Las 0 escrituras medidas lo respaldan, pero no es una aserción.
- **Qué hacer:** opcional, afirmar en Verificación que nombre, correo y roles siguen iguales.
- **¿Se descarta con certeza?** Sí.

### AC4: Desactivación de cuentas sin pérdida de historial

#### Caso AC4-001 · Desactivación y reactivación de una cuenta

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Defecto real (D-2, Baja), con el test en PASSED (supuesto S-1).
- **Por qué:**
  - las 77 consultas (54 lecturas, 7 escrituras, 36 duplicadas) no cambian en los 17 commits, y los avisos, el rol, el área y el ingreso final prueban lo que el test dice;
  - pero el caso promete que "al reactivarla vuelve a entrar con su contraseña", y E3 muestra que no es así si la cuenta acumuló un bloqueo mientras estaba desactivada;
  - el test no lo ve porque la cuenta no tiene intentos fallidos.
- **Observaciones de la prueba:**
  - dos `refresh_from_db` en Ejecución; uno es necesario para el valor intermedio `activa_tras_desactivar` (C-11);
  - paga R-2 en los dos `POST`;
  - el ingreso final con `cliente()` nuevo está bien: no reutiliza la sesión del administrador.
- **Qué hacer:** reportar D-2. Agregar una variante con 5 intentos fallidos antes de reactivar, que hoy fallaría.
- **¿Se descarta con certeza?** El resultado del test, sí. El cumplimiento del caso en general, no: D-2 lo contradice (E3).

#### Caso AC4-002 · Ingreso con una cuenta desactivada

- **Salud:** 95. Bajo 100: `memoria_final_mb` 50 (0,279 frente a 0,278 MB, con tolerancia 0).
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:**
  - una diferencia de 1 KB contra una tolerancia de 0 vale 50 puntos; el ruido medido llega a 8 KB;
  - las 16 consultas no cambian;
  - el oráculo es el mensaje genérico literal de US-01 que manda ADR-G-01 (Aceptado), aplicado en `5027214` antes de esta medición.
- **Observaciones de la prueba:**
  - paga R-1 en cada uno de los dos ingresos (E4), de forma constante desde `2aa7fc9`;
  - la nota de ADR-G-01 aún dice "marcado `decision_pendiente`" (C-15);
  - es uno de los 3 tests que pasarían sin US-08 (E13), porque la puerta ya rechazaba cuentas inactivas.
- **Qué hacer:** C-1. Actualizar ADR-G-01.
- **¿Se descarta con certeza?** Sí: 1 KB está dentro del ruido y la tolerancia 0 es un artefacto.

#### Caso AC4-003 · Pérdida del acceso con sesión abierta

- **Salud:** 98. Bajo 100: `memoria_peak_mb` 91, `memoria_final_mb` 91 (+4 KB).
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:** 33 consultas (27 lecturas, 2 escrituras) iguales en los 17 commits. +4 KB en las dos métricas de memoria quedan dentro del ruido. El `302` a la puerta exacta `/solicitante/entrar/` en la acción siguiente prueba el criterio.
- **Observaciones de la prueba:** usa `/solicitar/mis-solicitudes/`, una pantalla de US-09, en Ejecución. No cambió en esta ventana, pero puede heredar costos de esa historia como en C-4.
- **Qué hacer:** C-1. Si la pantalla empieza a cambiar, usar `/solicitar/`, que existe desde `283a6c6`.
- **¿Se descarta con certeza?** Sí en la práctica: +4 KB está dentro del ruido medido.

#### Caso AC4-004 · Conservación de reservas e historial

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 9 commits desde `fe9d8f1`. Antes:
  - `NoReverseMatch: sanciones_de` en `2aa7fc9` y `be6edc7`, un anacronismo: la ruta es de US-12 y llega en `561bba1`;
  - `assert ('#1' in '')` en 6 commits de `561bba1` a `9d2b77c`, por un defecto real de la época: el administrador sin `is_staff` era redirigido fuera del historial. `fe9d8f1` lo corrigió.
- **Veredicto:** Posible FP del resultado (parte de sanciones).
- **Por qué:**
  - el historial sí prueba el criterio: E2 muestra que "#1" y "Rosa Prueba" desaparecen si la solicitud no está resuelta, así que esa aserción puede fallar, y el tramo de 6 commits lo demostró en el CSV;
  - la ficha de sanciones solo afirma `200`, y E2 muestra que responde `200` también a una cuenta sin ningún historial: esa aserción no puede fallar;
  - salud aparte, `287be7d` (US-12) sube `sanciones_de` de 8 a 9 consultas (E12c, X), escondido por C-13 con 4 commits antes y 5 después.
- **Observaciones de la prueba:**
  - `solicitud.refresh_from_db()` está en Ejecución (C-11);
  - ADR-08-02 (Aceptado) fija que los "reportes" del criterio son el historial y las sanciones;
  - la solicitud rechazada no es una sanción, así que la ficha de sanciones nunca tendría algo que mostrar en este Setup.
- **Qué hacer:** crear en Setup una sanción real de la cuenta (por ejemplo una inasistencia) y afirmar que la ficha la muestra después de la desactivación. Llevar el `refresh_from_db` a Verificación.
- **¿Se descarta con certeza?** El historial, sí. Las sanciones, no: el oráculo actual no distingue una ficha con datos de una vacía.

#### Caso AC4-005 · Imposibilidad de eliminar una cuenta

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud 100 por construcción (C-13).
- **Por qué:**
  - pasa de 14 a 15 consultas (de 11 a 12 lecturas) en `fe9d8f1`: el `POST` del superusuario al panel ahora consulta su rol (E12b, V);
  - queda en 100 solo porque el salto está en la mitad de la ventana;
  - los tres códigos (`403`, `403`, `400`) y la cuenta que sigue existiendo prueban el criterio.
- **Observaciones de la prueba:** el `POST` de borrado manda `{"post": "yes"}` y recibe `403`, lo que confirma que el permiso se niega antes de la confirmación.
- **Qué hacer:** nada en el test; ver C-13 para la herramienta.
- **¿Se descarta con certeza?** El resultado, sí. La salud 100 no refleja el +1 real.

### AC5: Acceso a pantallas según el rol

#### Caso AC5-001 · Acceso a las pantallas de cada rol

- **Salud:** 60. Bajo 100:
  - `consultas_db` 0 (81 frente a 78);
  - `consultas_lectura` 0 (73 frente a 70);
  - `memoria_peak_mb` 0;
  - `memoria_final_mb` 0.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - las consultas suben en tres commits: `d7a12ff` +1 (`/solicitar/`, X), `fe9d8f1` +2 (historial del validador: 1 V y 1 R por R-3) y `7770bef` +3 (`/solicitar/`, `/validador/` y `/configuracion/bloques/`, X);
  - el objetivo es 78, el valor entre `fe9d8f1` y `7770bef`, así que los +3 de `7770bef` dejan las dos métricas en 0;
  - la memoria `peak` sube 246 KB en `7770bef`;
  - sin memoria y sin los saltos X, 100.
- **Observaciones de la prueba:**
  - `PANTALLAS` no incluye el historial de validación para el administrador, aunque el criterio AC5 dice "El administrador también accede al historial de validación"; solo AC4-004 lo cubre, de forma indirecta;
  - las 8 pantallas son la acción que se prueba: no se pueden llevar a Verificación.
- **Qué hacer:**
  - aceptar el X y anotarlo en las Notas del caso;
  - agregar la pantalla `historial_validacion` al administrador;
  - reportar R-3.
- **¿Se descarta con certeza?** Sí para las consultas (E12a, E12b, E12d). La memoria, como en AC1-003.

#### Caso AC5-002 · Bloqueo de pantallas ajenas al rol

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud 100 por construcción (C-13).
- **Por qué:**
  - en `fe9d8f1` pasa de 72 a 78 consultas (de 72 a 76 lecturas) y suma 500 KB de memoria;
  - E12b lo explica: +1 en el historial del solicitante, +1 en el del apoyo, y el historial del administrador pasa de `302` (3 consultas) a `200` (7), porque el administrador ya puede verlo;
  - es un costo V, la corrección del defecto de la época de AC4-004;
  - la mediana lo esconde (8 commits antes, 9 después).
- **Observaciones de la prueba:**
  - el `continue` salta la aserción del administrador en el historial, pero la petición se hace igual en Ejecución: paga +4 consultas y +500 KB que nadie verifica;
  - el mismo `continue` hizo que este test pasara antes de `fe9d8f1`, cuando esa petición daba `302`, el defecto que sí vio AC4-004;
  - el oráculo `"/entrar/" in Location` acepta cualquier puerta; E9 muestra que cada pantalla lleva a una puerta distinta;
  - ADR-08-02 (Aceptado) es la base del salto.
- **Qué hacer:**
  - no pedir la pantalla saltada: filtrarla al armar `respuestas`, o afirmar `200` para ella;
  - afirmar la puerta exacta de cada rol ajeno.
- **¿Se descarta con certeza?** El resultado, sí. La salud 100 esconde el +6 y los +500 KB (C-13).

#### Caso AC5-003 · Usuario con varios roles

- **Salud:** 64. Bajo 100:
  - `consultas_db` 0 (65 frente a 63);
  - `consultas_lectura` 0 (57 frente a 55);
  - `memoria_peak_mb` 1;
  - `memoria_final_mb` 40.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - +1 en `d7a12ff` (`/solicitar/`), +2 en `fe9d8f1` (historial: 1 V y 1 R) y +2 en `7770bef` (`/solicitar/` y `/validador/`);
  - el objetivo queda en 63, el valor de `fe9d8f1` a `eed76db`, y los +2 de `7770bef` llevan las dos métricas a 0;
  - la memoria `peak` sube 169 KB en `7770bef`;
  - sin memoria y sin los saltos X, 100.
- **Observaciones de la prueba:**
  - las 302 de las pantallas de apoyo y de administración se afirman sin destino;
  - la regla de la puerta frente a varios roles está en ADR-G-10 (Aceptado), y el test no la toca (solo usa la sesión);
  - las 8 peticiones son la acción probada.
- **Qué hacer:** aceptar el X y anotarlo. Afirmar la puerta de destino de cada 302.
- **¿Se descarta con certeza?** Sí para las consultas (E12a, E12b, E12d). La memoria, como en AC1-003.

#### Caso AC5-004 · Acciones protegidas por rol

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud 100 por construcción (C-13).
- **Por qué:**
  - pasa de 13 a 15 consultas, todas lecturas, en `fe9d8f1`, con una duplicada más (de 2 a 3);
  - `puede_validar` consulta ahora el rol de administrador en las dos aprobaciones (E12b, V);
  - la salud no lo muestra por la posición del salto;
  - la solicitud que sigue pendiente prueba que la aprobación no ocurrió.
- **Observaciones de la prueba:**
  - el oráculo `"/entrar/" in Location` es genérico; E9 da las puertas exactas: `/validacion/entrar/` para la aprobación, `/configuracion/entrar/` para las reglas y `/apoyo/entrar/` para el check-out;
  - el check-out con "codigo-falso" da `302` por el rol y no por el código, porque el apoyo con el mismo código recibe `404` (E9); el caso es válido, pero conviene anotarlo;
  - no verifica que `Parametros.intentos_maximos` siga en 5;
  - `solicitud.refresh_from_db()` está en Ejecución (C-11);
  - es uno de los 3 tests que pasarían sin US-08 (E13).
- **Qué hacer:** afirmar la puerta exacta de cada acción y que los parámetros no cambiaron. Llevar el `refresh_from_db` a Verificación.
- **¿Se descarta con certeza?** El resultado, sí (E9 confirma el motivo de cada `302`). La salud 100 no refleja el +2.

#### Caso AC5-005 · Ingreso por la puerta de un rol que no se tiene

- **Salud:** 95. Bajo 100: `memoria_peak_mb` 50 (0,334 frente a 0,333 MB).
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:** 1 KB de diferencia en `peak` vale 50 puntos con la tolerancia actual. Las 15 consultas no cambian en los 17 commits. Los tres ingresos responden `200` sin `HX-Redirect` y sin sesión.
- **Observaciones de la prueba:**
  - el mensaje se afirma con `startswith("Correo o contraseña incorrectos.")`, no completo; es suficiente para no revelar la cuenta;
  - la regla está en ADR-G-10 (Aceptado);
  - es uno de los 3 tests que pasarían sin US-08 (E13).
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí: 1 KB está dentro del ruido.

#### Caso AC5-006 · Cuenta técnica sin rol

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 9 commits desde `fe9d8f1`. Antes, FAILED en 8 commits (`2aa7fc9` a `9d2b77c`) con `AssertionError: panel_bloques`.
- **Veredicto:** Sano.
- **Por qué:**
  - el fallo de los 8 commits no es un anacronismo ni un defecto: el código de `2aa7fc9` dejaba entrar a `is_staff` al panel como regla provisional, escrita así en el código, y `fe9d8f1` cambió el requisito;
  - desde entonces, 17 consultas, todas lecturas, en los 9 commits;
  - la ventana es corta (C-7), pero sin saltos.
- **Observaciones de la prueba:**
  - solo prueba la primera pantalla de cada rol y afirma `302` sin destino;
  - la cuenta técnica del criterio es "de soporte"; el test usa `is_staff` sin superusuario, que es el caso más estricto y está bien.
- **Qué hacer:** opcional, afirmar el destino de cada `302`.
- **¿Se descarta con certeza?** Sí.

### AC6: Al menos un administrador activo

#### Caso AC6-001 · Desactivación del último administrador

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Sano.
- **Por qué:**
  - 22 consultas, compuestas por 7 lecturas y 15 marcadores (E11), iguales en los 17 commits;
  - los dos caminos, el servicio y el `save` directo, reciben el mensaje literal y la cuenta sigue activa;
  - E1d confirma que el formulario real de `/admin/` también se frena, que es lo que el `save` directo simula.
- **Observaciones de la prueba:**
  - `admin.refresh_from_db()` está en Ejecución (C-11);
  - la nota explica bien por qué no se usa el panel;
  - la tolerancia de memoria es 0 (C-1), sin efecto.
- **Qué hacer:** llevar el `refresh_from_db` a Verificación.
- **¿Se descarta con certeza?** Sí.

#### Caso AC6-002 · Retiro del rol al último administrador

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Defecto real (D-1, Media), con el test en PASSED (supuesto S-1).
- **Por qué:**
  - 13 consultas (4 lecturas y 9 marcadores) iguales en los 17 commits, y los tres caminos de la relación reciben el mensaje literal;
  - pero el caso dice "desde el panel ni desde la administración de Django", y E1a y E1b muestran dos caminos de la administración que dejan 0 administradores: borrar y renombrar el grupo;
  - la nota del caso ("lo frena la señal `m2m_changed`… que es lo que usa la administración de Django") vale para el formulario de usuario (E1d), no para el de grupos.
- **Observaciones de la prueba:**
  - no recorre el panel, aunque el caso lo nombra; la nota explica por qué y E1d cubre `/admin/`;
  - `admin.tiene_rol` en Verificación hace una consulta, lo cual es correcto.
- **Qué hacer:** reportar D-1. Agregar el borrado y el cambio de nombre del grupo, que hoy fallarían.
- **¿Se descarta con certeza?** El resultado del test, sí. El cumplimiento del criterio, no: D-1 lo contradice.

#### Caso AC6-003 · Desactivación de un administrador cuando queda otro activo

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud 100 por construcción (C-13).
- **Por qué:**
  - de 26 a 28 consultas (de 19 a 21 lecturas) y una duplicada más en `fe9d8f1`;
  - el `POST` del superusuario y el `GET` que sigue al `follow` consultan cada uno su rol (E12b, V);
  - la salud no lo muestra por la posición del salto;
  - el aviso literal y los dos estados prueban el criterio.
- **Observaciones de la prueba:**
  - `segundo.refresh_from_db()` en Ejecución (C-11);
  - el camino del administrador sin superusuario que intenta desactivar a otro administrador no está cubierto; E6 muestra que se rechaza con "Solo el superusuario cambia la cuenta de otro administrador.".
- **Qué hacer:** agregar el camino de E6 aquí o en AC6-006. Llevar el `refresh_from_db` a Verificación.
- **¿Se descarta con certeza?** El resultado, sí. La salud 100 no refleja el +2.

#### Caso AC6-004 · Bajas simultáneas de administradores

- **Salud:** 100, sin métricas bajo 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Sano.
- **Por qué:** 29 consultas (14 lecturas, 2 escrituras, el resto marcadores) iguales en los 17 commits. La primera baja se aplica, la segunda recibe el mensaje literal y la lista de administradores activos es exactamente `[uno]`.
- **Observaciones de la prueba:**
  - la simultaneidad se simula en secuencia (ADR-G-12, Aceptado, y nota del caso);
  - con concurrencia real hay un riesgo que no se pudo verificar: T1 bloquea a `dos` y necesita a `uno`, T2 al revés. PostgreSQL podría resolverlo con un *deadlock* y un error 500 en vez del mensaje. Probarlo pide PostgreSQL e hilos, fuera del alcance de este análisis;
  - la lista de administradores activos se lee en Ejecución (C-11).
- **Qué hacer:** llevar la lista a Verificación. Si el equipo agrega pruebas con hilos (opción 2 de ADR-G-12), este caso es candidato.
- **¿Se descarta con certeza?** Para la ejecución en secuencia, sí. Para la concurrencia real, no: el riesgo de *deadlock* no se puede descartar con SQLite.

#### Caso AC6-005 · Autodesactivación y retiro del propio rol

- **Salud:** 97. Bajo 100: `memoria_peak_mb` 82 (0,860 frente a 0,851 MB), `memoria_final_mb` 90.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:**
  - la baja es de memoria: +9 KB en `peak`, apenas sobre el máximo de ruido medido;
  - además, en `fe9d8f1` las consultas pasan de 31 a 34 (de 23 a 26 lecturas, duplicadas de 13 a 16), escondidas por C-13: son las peticiones del superusuario que ahora consultan su rol (V);
  - los dos mensajes literales y la cuenta que sigue activa con su rol prueban el criterio.
- **Observaciones de la prueba:**
  - `soporte.refresh_from_db()` en Ejecución (C-11);
  - la regla está en ADR-08-01 (Aceptado).
- **Qué hacer:** C-1 y C-13.
- **¿Se descarta con certeza?** La memoria, no con certeza: +9 KB está en el borde del ruido y con una sola muestra no se puede separar. Las consultas, sí: el +3 es V (E12b), aunque la salud no lo muestre.

#### Caso AC6-006 · Asignación y retiro del rol de administrador

- **Salud:** 100. Bajo 100: `memoria_final_mb` 95. El promedio de 99,5 se redondea a 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud 100 por construcción (C-13).
- **Por qué:**
  - de 47 a 48 consultas (de 32 a 33 lecturas) en `fe9d8f1`, por el `POST` del superusuario (E12b, V), escondido por la mediana;
  - el 95 de `memoria_final_mb` es ruido;
  - el test prueba los tres lados de la regla: no se ofrece el rol, no se edita la cuenta ajena y el superusuario sí crea un administrador.
- **Observaciones de la prueba:**
  - la nota del caso dice "Regla vigente mientras se discute el AC6", pero ADR-08-01 está Aceptado (C-15);
  - no prueba que el superusuario pueda **quitar** el rol, aunque el título dice "Asignación y retiro";
  - `Usuario.objects.filter(...).first()` y `segundo.refresh_from_db()` están en Ejecución (C-11).
- **Qué hacer:** actualizar la nota y agregar el retiro del rol por el superusuario. Llevar las lecturas a Verificación.
- **¿Se descarta con certeza?** El resultado, sí, salvo el retiro, que no se prueba. La salud 100 no refleja el +1.

---

## 7. Salud global recalculada

Calculada con la reimplementación M1 sobre el mismo CSV:

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (todos, sin excluir nada) | 32 | 94,9 (informe: 95) |
| Regla del protocolo: excluir los `sin_passed` y dejar los defectos con `!sin_passed` en 0. No hay ninguno de los dos: D-1 y D-2 están en tests que pasan | 32 | **94,9** |
| Sin las métricas de memoria (C-1) | 32 | 96,9 |
| Sin memoria y con `consultas_db` = lectura + escritura (C-1 y C-3) | 32 | 96,9 |
| Sin memoria y sin los saltos X demostrados en E12a y E12d (C-1 y C-4) | 32 | **100,0** |
| Con memoria y sin los saltos X (solo C-4) | 32 | 97,4 |

Tests bajo 100 en cada escenario:

| Test | Informe | Sin memoria | Sin memoria y sin X | Con memoria y sin X |
| --- | --- | --- | --- | --- |
| AC1-003 | 65 | 75 | 100 | 85 |
| AC3-001 | 99 | 100 | 100 | 99 |
| AC3-004 | 64 | 75 | 100 | 84 |
| AC4-002 | 95 | 100 | 100 | 95 |
| AC4-003 | 98 | 100 | 100 | 98 |
| AC5-001 | 60 | 75 | 100 | 80 |
| AC5-003 | 64 | 75 | 100 | 84 |
| AC5-005 | 95 | 100 | 100 | 95 |
| AC6-005 | 97 | 100 | 100 | 97 |

Lectura de la tabla:

- Que `consultas_db` = lectura + escritura no cambie nada confirma que los marcadores de transacción y los `DECLARE` (C-3, C-14) son constantes en toda la ventana.
- Los artefactos demostrables explican el total de la baja: el 100,0 del escenario sin memoria y sin X no deja ninguna baja atribuible a US-08.
- **El escenario inverso (C-13):** si `fe9d8f1` tuviera un commit más antes del salto, `consultas_db` y `consultas_lectura` caerían a 0 en AC1-001, AC4-005, AC5-002, AC5-004, AC6-003, AC6-005 y AC6-006. Cada uno perdería al menos 20 puntos y la global bajaría unos 5. Ese costo es real y en su mayor parte V; la cifra de 94,9 no lo contiene.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Prioridad |
| --- | --- | --- | --- | --- |
| 1 | Reportar D-1: proteger los grupos de `Rol` contra el borrado y el cambio de nombre | Desarrollo, `personas/admin.py` o señales sobre `Group` | AC6-002 | Media |
| 2 | Agregar al caso AC6-002 el borrado y el cambio de nombre del grupo por `/admin/auth/group/` | `.md` y `.py` de US-08 | D-1 | Media |
| 3 | Que `conftest.py` conserve el historial si el CSV tiene columnas extra | `src/conftest.py` | C-10 | Alta (riesgo de pérdida de datos) |
| 4 | Detectar escalones persistentes en las series o mostrarlos aunque la puntuación sea 100 | `qa-metricas` | C-13 (8 tests) | Alta para la lectura del informe |
| 5 | Piso de tolerancia de memoria ≥ 8 KB, memoria en 5 repeticiones y control vacío | `qa-metricas`, runner | C-1 (10 tests con alguna métrica de memoria bajo 100) | Alta |
| 6 | Tolerancia mínima en los conteos | `qa-metricas` | C-2 | Media |
| 7 | Dar a AC4-004 una sanción real en Setup y afirmarla en la ficha | AC4-004 | Posible FP del resultado | Media |
| 8 | Quitar del Ejecución de AC1-003 el `force_login` y los dos `GET` | AC1-003 | C-4, C-11 | Media |
| 9 | Anotar el X de las pantallas en las Notas de AC3-004, AC5-001 y AC5-003 | `.md` de US-08 | C-4 | Baja |
| 10 | Reportar D-2: limpiar el bloqueo al reactivar o cambiar el aviso, y decidir si una cuenta desactivada acumula intentos | Desarrollo, `personas/services.py`; equipo | AC4-001 | Baja |
| 11 | Agregar a AC4-001 la variante con intentos fallidos previos | AC4-001 | D-2 | Baja |
| 12 | No pedir la pantalla saltada con `continue` y afirmar la puerta exacta | AC5-002 | Oráculo débil | Baja |
| 13 | Afirmar la puerta exacta y que los parámetros no cambiaron | AC5-004, AC5-003, AC5-006 | Oráculo genérico | Baja |
| 14 | Afirmar el enlace del correo de bienvenida | AC1-002 | Hueco de oráculo | Baja |
| 15 | Cubrir la edición por envío directo y los clientes de apoyo y técnica | AC1-006 | Hueco de alcance | Baja |
| 16 | Cubrir el retiro del rol por el superusuario y el camino de E6 | AC6-006, AC6-003 | Hueco de alcance | Baja |
| 17 | Agregar el historial de validación del administrador | AC5-001 | Hueco de alcance | Baja |
| 18 | Literales en vez de `Rol.values`; texto de los errores de roles; error junto a su campo; `status_code` en AC2-002 | AC1-001, AC1-005, AC1-004, AC3-002, AC2-002 | Oráculos (5.3) | Baja |
| 19 | Mover `refresh_from_db` y lecturas de estado a Verificación | Los 13 tests de C-11 | C-11 | Baja |
| 20 | Clasificar `DECLARE … CURSOR FOR SELECT` como lectura | `src/conftest.py` | C-14 | Baja |
| 21 | Contar aparte `SAVEPOINT`, `RELEASE` y `ROLLBACK TO` | `src/conftest.py` | C-3 | Baja en US-08 (alta en US-01) |
| 22 | Reportar R-1, R-2 y R-3 | Desarrollo, `personas/models.py`, `personas/views.py`, `personas/permisos.py` | R-1 a R-3 | Baja |
| 23 | Actualizar ADR-G-01 y la nota de AC6-006; decidir el destino de AC7 a AC11; corregir el texto del marcador `us08` | ADR, `.md` de US-08, `pytest.ini` | C-15 | Baja |
| 24 | Fecha del commit en el informe y filas copiadas fuera de σ | `qa-metricas` | C-5, C-6 | Baja |
| 25 | Restaurar la exclusión de `sin_passed` o actualizar el protocolo | Equipo | C-8 (sin efecto en US-08) | Baja en US-08 |

---

## 9. Referencias

- Protocolo QA (`docs/tests/protocolo-qa.md`):
  - 4.2 (etiquetas), 5.3 (oráculos), 5.4 (historial), 5.5 (casos sin implementar);
  - 6.3 (cuidados), 6.4 (cálculo de salud);
  - 7.1 a 7.4 (auditoría, falsos positivos conocidos, `sin_passed`, reproducción);
  - 9.1 (prioridades), 9.2 (defecto real con el test en PASSED);
  - 13.1 a 13.3 (herramientas de verificación).
- Decisiones de US-08 (`docs/adr/adr-us-08-gestion-de-roles-y-usuarios.md`):
  - ADR-08-01 (Aceptado): quién da y quita el rol de administrador. Casos AC1-005 y AC6-001 a AC6-006.
  - ADR-08-02 (Aceptado): correo de bienvenida, historial del administrador y alcance de "historiales y reportes". Casos AC1-002, AC4-004 y AC5-002.
- Decisiones generales (`docs/adr/adr-general.md`):
  - ADR-G-01 (Aceptado): mensaje genérico para la cuenta desactivada. Caso AC4-002.
  - ADR-G-10 (Aceptado): puerta de ingreso frente a roles. Casos AC5-003 y AC5-005.
  - ADR-G-12 (Aceptado): concurrencia simulada en secuencia. Casos AC2-004 y AC6-004.
  - ADR-G-16: duración del bloqueo. Relevante para D-2.
- Commits de `main` citados:
  - `e940d8f` (inicio del repositorio), `53e9928` (PR #2), `f357707` (#3), `283a6c6` (#16), `e61af05` (#49);
  - `2aa7fc9` (#51), `be6edc7` (#52), `561bba1` (#53), `d7a12ff` (#54), `72ac1e6` (#50);
  - `0190b2b` (#55), `725d165` (#56), `9d2b77c` (#57), `fe9d8f1` (#58), `50acfac` (#59);
  - `63c714a` (#60), `e6f50ac` (#62), `287be7d` (#61), `69c938b` (#63), `eed76db` (#64);
  - `7770bef` (#65), `d9c19fc` (#66).
- Commits de la rama `fix/casos-prueba` citados:
  - `9977be8`: implementación de los casos de US-08;
  - `5027214`: aplicación de los ADR a criterios y casos; quitó `decision_pendiente` de AC4-002.
- Herramienta: `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`, `min_especial`); commit `c7d06e8` (deja de excluir los tests sin PASSED).
- Fuente de psycopg citada en C-14: `psycopg/_server_cursor_base.py`, `_make_declare_statement`.
