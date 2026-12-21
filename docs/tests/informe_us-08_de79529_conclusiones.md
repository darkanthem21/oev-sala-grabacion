# Conclusiones del cruce: informe US-08 (de79529) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-21 |
| Rama | `fix/casos-prueba` (sobre `main` en `de79529`) |
| Informe analizado | `docs/tests/informe_us-08_de79529.md` (33 tests, 66 commits, salud global 93/100, 0 excluidos por etiqueta) |
| Datos crudos | `docs/tests/1-us-08.csv` (9057 líneas, 20 columnas) |
| Casos documentados | `docs/tests/us-08-gestion-de-roles-y-usuarios.md` |
| Implementación de las pruebas | `src/personas/tests/test_gestion_de_usuarios.py` |
| Código revisado (solo lectura) | `personas/models.py` (`Usuario.save`, `tiene_rol`, `es_administrador`, `esta_bloqueado`, `impedir_quedar_sin_administrador`, `_sin_quitar_el_ultimo_administrador`); `personas/services.py` (`foto_de_cuenta`, `registrar_cambios_de_cuenta`, `puede_cambiar_cuenta`, `_exigir_que_pueda`, `guardar_usuario`, `cambiar_estado_de_cuenta`, `enviar_acceso`); `personas/forms.py` (`UsuarioForm`: `__init__`, `clean_email`, `clean_roles`); `personas/views.py` (`entrar`, `_registrar_fallo`, `usuario`); `personas/admin.py` (`UsuarioAdmin`; `Group` con el registro por defecto); `personas/permisos.py` (`solo_administradores`); `personas/templates/personas/usuario.html`; `oev/urls.py` (`panel`); `src/conftest.py` y `src/utiles_pruebas.py` |
| Motor de salud revisado | `../qa-metricas`: `src/domain.js` y `config.json` |
| Heredado del ciclo anterior | 6 Observaciones QA; 4 Notas `Ajuste de salud:`, 0 `Posible falso positivo:`, 9 `Costo explicado:`, 1 `Depende de ADR` |
| Supuestos | (1) Historia US-08; `de79529` es a la vez el nombre del único informe de la herramienta para US-08, su «Último commit», el último commit del CSV y `HEAD` de `main`. (2) N se calcula sobre la subida de la métrica por encima de su objetivo (la mediana de las PASSED): los saltos ajenos anteriores a la mediana ya están dentro del objetivo y no cuentan; en memoria solo cuentan los saltos mayores que la tolerancia de 8 KB. (3) Las reproducciones corren en SQLite; P1 dio en los 33 tests la misma mediana de `consultas_db` que el CSV en `de79529`, así que las cifras de consultas de E-n se comparan con el CSV; la memoria y los tiempos no se reproducen. (4) `fe9d8f1` (PR #58, primer administrador y cuenta técnica) es código de US-08: su costo es V, no X. (5) R-1 tiene una sola Observación QA, la de AC3-001, que nombra a los demás casos que pasan por el `POST` del panel de cuentas; esos casos quedan Sano, porque el costo está desde `2aa7fc9` y su salud no baja. (6) AC1-001 y AC1-005 pasan, pero son Defecto real porque E4 confirma sus Observaciones fuera de pytest (10.1). (7) Las correcciones de E7, E8 y E10 se midieron en copias del scratchpad: prueban que la corrección propuesta basta y no rompe otras pruebas; no son el cambio que se pide. (8) El árbol tiene cambios sin confirmar que no son de este pipeline (`docs/adr/adr-general.md`, `docs/adr/adr-us-15-checkout-de-constancia.md`, varios `docs/tests/*.md` e informes de otras historias); se leyeron como están. Dos de ellos cambiaron durante la sesión (C-6) |

Este documento es la única salida del pipeline 3. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta: cada hallazgo lleva su destino y lo aplica el pipeline 4 (`docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`).

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-6)
5. Defectos reales (D-1 a D-4) y observaciones reales menores (R-1 a R-2)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-08? Un **falso positivo de salud** es una métrica baja que no se debe a US-08: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Los veredictos y los destinos son los del pipeline 3 del ciclo QA (`docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, sección 10). Cada punto de «Qué hacer» empieza con su destino: A.1 Observación QA, A.2 corrección por código, A.3 `posible_falso_positivo`, A.4 Nota y ajuste de salud, A.5 ADR, A.6 informe rezagado, B pendientes de la herramienta.

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n, con su tipo: FP, X, V, documental u operativo) y cada test las cita. Los defectos reales son D-n y las observaciones reales menores R-n (sección 5).

---

## 2. Resumen

1. **Los 33 tests quedan en tres veredictos.** Sano: 23. Resultado real, salud FP: 4 (AC1-003, AC3-004, AC5-001, AC5-003). Defecto real: 6 (AC6-002 por D-1, AC4-006 por D-2, AC1-001 por D-3, AC1-005 por D-4, AC3-001 por R-1 y AC4-002 por R-2). Ninguno es Resultado real con costo necesario, No implementado ni Posible FP del resultado.
2. **Hay cuatro defectos reales y dos costos evitables, todos heredados y todos reproducidos en `de79529`.** D-1 (Media, AC6-002): desde `/admin/auth/group/` se renombra o se borra el grupo Administrador y quedan 0 administradores activos; si se borra el de otro rol, el panel crea la cuenta sin ese rol y avisa «Creaste la cuenta…» (E3). D-2 (Baja, AC4-006): tras 5 intentos con la cuenta desactivada, la reactivación avisa «Puede volver a entrar» pero la puerta la rechaza 15 minutos (E1). D-3 (Baja, AC1-001): el grupo de roles no dice que es obligatorio (E4). D-4 (Baja, AC1-005): el error de un rol inexistente trata de usted (E4). R-1 (Baja, AC3-001): el `POST` de edición hace 30 consultas, 10 repetidas; con la corrección, 26 (E5, E7). R-2 (Baja, AC4-002): cada ingreso fallido de una cuenta desactivada suma la consulta de la regla del último administrador (E2: 6 frente a 5; E7: 5 con la corrección).
3. **La salud baja por código de otras historias, no por una regresión de US-08.** Los cuatro tests bajo 100 que pasan abren pantallas de otras historias como parte del criterio: los bloques por área de US-05 (`7770bef`) suben de 97 a 238 KB el pico y de 1 a 3 consultas, y las correcciones del asistente de US-02 (`5f55e1f`) y las marcas de tope de US-04 (`758fc2d`) suman 1 consulta cada una (C-1). El único costo propio, la lectura del rol de `fe9d8f1` (C-3), ya lo absorbió la mediana. Los otros dos bajo 100 (AC4-006 y AC6-002, en 0) son D-2 y D-1.
4. **La salud global es 93 en la herramienta, 92,61 en la reproducción M1 y 93,82 prevista tras el consumo.** M1 reproduce los 33 tests sin diferencias. Sin C-1 completo queda en 93,94; el resto hasta 100 son D-1 y D-2, que no son artefactos. Con D-1 y D-2 corregidos subiría a 99,88.
5. **No hay posibles falsos positivos del resultado.** Los oráculos de AC4-006 y AC6-002 fallan por el defecto que dicen probar (E1, E3) y E7/E8 muestran que pasan con la corrección. Hay dos huecos de cobertura que se corrigen con A.2: la llegada por la puerta y la raíz `/` de una cuenta con varios roles no tienen caso en US-08 (ADR-G-10), y AC4-004 prueba una solicitud rechazada en vez de una reserva pasada.
6. **Lo heredado sigue, con cifras al día.** Las 6 Observaciones QA siguen en `de79529`: se cambia el commit `d9c19fc` por `de79529` y se precisan las cifras de R-1 y R-2. Las 4 Notas `Ajuste de salud:` se vuelven a proponer con N nuevos y los commits que faltaban (`5f55e1f`, `758fc2d`): `memoria_final_mb` pasa de `sum_60`, `sum_50`, `sum_80` y `sum_60` a `sum_80`, `sum_80`, `sum_90` y `sum_70` (AC1-003, AC3-004, AC5-001 y AC5-003), `memoria_peak_mb` de AC3-004 de `sum_80` a `sum_90`, y las consultas de AC5-001 y AC5-003 de `sum_70` y `sum_60` a `sum_90`. De las 9 `Costo explicado:`, 6 son ciertas, 2 tienen la cifra mal (AC5-002 dice +4 y son +2; AC6-006 dice +1 y son +3) y la de AC5-001 se quita; a todas les falta `consultas_db`. La Nota `Depende de ADR-G-17` sigue. No hay `Posible falso positivo:` heredados.
7. **Sin riesgos operativos de la medición.** El CSV no tiene filas ajenas a la primera línea de `main` (script 12.3: 0 de 9056). La huella de 65 archivos dio 63 iguales; los 2 distintos son documentos de US-17 y US-20 que otro proceso cambió durante la sesión, ajenos a US-08 (C-6).

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación en Python del motor de `../qa-metricas` (`src/domain.js` y `config.json`: objetivo por mediana o mínimo especial, tolerancia, límite cero, puntaje, ajustes y promedio), sobre los 66 commits de la primera línea de `main` | 33 de 33 saludes iguales al informe. Global 92,61, que el informe muestra como 93. El `.md` no trae etiquetas del campo 8, así que no hay exclusiones. Con la reimplementación se calcularon los N y la sección 7 |
| M2 | Serie por commit de cada métrica (12.1) y clasificación de cada salto con `git show --stat` | Consultas: +1 a +3 lecturas en `fe9d8f1` en 8 tests (V, C-3); +1 en `d7a12ff` (AC1-003, AC5-003), +1 a +3 en `7770bef` (AC1-003, AC3-004, AC5-001, AC5-003), +1 en `5f55e1f` y +1 en `758fc2d` (AC1-003, AC5-001, AC5-003), todos X (C-1); +1 en `287be7d` (AC4-004, X, absorbido); −1 y −3 en `0ee34aa` (AC4-001, AC5-005, mejoras X). Pico de memoria: +97 a +238 KB en `7770bef` y +14 KB en `758fc2d` (AC5-001), X. Pico transitorio de +1,88 MB en `561bba1` y `d7a12ff`, que vuelve en `72ac1e6` (AC1-002, AC1-003, AC6-006; FP, C-5). Ninguno de `d7a12ff`, `7770bef`, `5f55e1f` ni `758fc2d` toca `personas` |
| M3 | Tramos de resultado por commit con su mensaje de error (12.2) | ERROR en los 45 primeros commits (`e940d8f` a `e61af05`): `ImportError: No module named 'oev.settings'` en `e940d8f` y `f357707`, y error de colección del módulo en los demás, porque importa `UsuarioForm` y `CambioUsuario`, que nacen en `2aa7fc9` (C-2). Desde `2aa7fc9`: 27 tests pasan en los 21 commits; AC1-006 (`AssertionError: técnica`), AC5-001 (`(Rol.ADMINISTRADOR, 'historial_validacion')`) y AC5-006 (`Administrador`) fallan hasta `9d2b77c` y pasan desde `fe9d8f1` (13 commits); AC4-004 falla con `NoReverseMatch: sanciones_de` en `2aa7fc9` y `be6edc7`, con `assert ('#1' in '')` de `561bba1` a `9d2b77c`, y pasa desde `fe9d8f1`. Fallos persistentes del oráculo: AC4-006 y AC6-002, con el mismo mensaje de `2aa7fc9` a `de79529` (sección 8 de qa-3: defecto real) |
| M4 | Ruido de memoria sobre código idéntico: 124 pares de commits consecutivos que no cambian `src/` fuera de las pruebas (`50acfac`, `eed76db`, `d9c19fc`, `de79529`) | `memoria_peak_mb`: mediana 0,48 KB, p90 1,2, p99 2,01, máximo 2,02. `memoria_final_mb`: mediana 0,53 KB, p90 1,38, p99 2,36, máximo 2,74. Ningún par supera 8 KB: se descarta la hipótesis «ruido de memoria sobre el piso» |
| M5 | Lectura completa de los 33 casos del `.md`, las 33 funciones del `.py` y el código de `main` que ejercitan | Correspondencia paso a comentario (qa-2, 5.4): 33 casos, 0 problemas. Fases bien ubicadas; en AC1-003 la cuenta nace en Ejecución, así que su `Usuario.objects.get` y su `cliente(cuenta)` no se pueden mover. AC2-004 y AC6-004 simulan la concurrencia en secuencia (ADR-G-12). El `src/` de la rama es el de `de79529`: solo difieren las pruebas, `src/conftest.py`, `src/utiles_pruebas.py` y `src/uso/checkout/README.md` |
| E1 | Script Django en `de79529`: 5 ingresos con la clave correcta y la cuenta desactivada, reactivación desde el panel e ingreso | Tras los 5 intentos: `intentos_fallidos` 0, `bloqueado_hasta` fijado, `esta_bloqueado` verdadero. El panel avisa «Reactivaste la cuenta de Rosa Prueba. Puede volver a entrar con su contraseña.». La puerta responde `200` con el error genérico y sin `HX-Redirect`; 30 s antes de vencer el bloqueo, `200`; 1 s después, `204` a `/solicitar/`. El bloqueo dura 15,0 minutos |
| E2 | Consultas de un `POST` a la puerta: cuenta desactivada con la clave correcta frente a cuenta activa con clave incorrecta | 6 frente a 5. La de más es la de `impedir_quedar_sin_administrador` (`SELECT personas_usuario.id … INNER JOIN … auth_group`), que llega por `Usuario.save` desde `_registrar_fallo`; en SQLite Django omite el `FOR UPDATE` |
| E3 | Grupos desde `/admin/auth/group/` como superusuario | Renombrar Administrador a «Jefatura»: `302`, el nombre cambia, 0 administradores activos, `es_administrador` de Ana falso y el panel la redirige (`302`). Borrar el grupo: `302`, el grupo y las membresías desaparecen, 0 administradores activos. Con el grupo Validador borrado, Ana crea una cuenta con el rol Validador: `200` con «Creaste la cuenta de Vera Prueba. Le llegará un correo…», y la cuenta queda sin roles |
| E4 | Formulario de cuenta nueva y envíos con un rol inexistente y sin roles | `first_name` y `email` llevan `required`; `last_name` no. El `fieldset` de roles tiene la leyenda «Roles» y el detalle «Cada rol abre su puerta de ingreso. Se puede tener más de uno.», sin `required` en las casillas ni texto de obligatorio. Rol inexistente: «Escoja una opción válida. Dueño no es una de las opciones disponibles.». Sin roles: «Elige al menos un rol.» |
| E5 | Consultas del `POST` de edición de una cuenta en el panel | Como administrador (no superusuario): `302`, 30 consultas, 10 repetidas: `tiene_rol` de la cuenta (`SELECT 1 … auth_group`) 4 veces, los nombres de sus grupos 4 veces, la cuenta 3 veces, las áreas 2 + 2, los nombres de áreas 2, y el correo revisado dos veces (`iexact` en `clean_email` y exacto en `validate_unique`). Como superusuario: 27 consultas, 7 repetidas. Guardar sin cambios: 10 (administrador) y 8 (superusuario) |
| E6 | Qué prueba `#<id>` en el historial de validación de AC4-004; y una reserva pasada (E6b) | `#1` aparece una vez, como enlace `<a href="/validacion/historial/1/">#1</a>`, y «Rosa Prueba» dos veces; con la solicitud borrada, 0 y 0. E6b: una solicitud `ACEPTADA` con fecha de hace 7 días, de una cuenta desactivada desde el panel, sigue en el historial (`200`, el enlace `#<id>` una vez, el nombre dos veces) y su estado no cambia |
| E7 | Copia del scratchpad con tres correcciones: formulario de lectura solo en el `GET` y `email` fuera de `validate_unique` (R-1); `impedir_quedar_sin_administrador` solo si `update_fields` es `None` o incluye `is_active` (R-2); `intentos_fallidos` y `bloqueado_hasta` en 0 al reactivar (D-2, opción 2 de ADR-G-17) | E5: 26 consultas (7 repetidas) como administrador y 24 (5) como superusuario; sin cambios, 7 y 6. E2: 5 frente a 5. Por test (SQLite): AC3-001 39 → 35 consultas, AC3-003 40 → 33, AC3-004 53 → 49, AC4-001 61 → 55, AC4-002 12 → 10, AC6-006 92 → 81. `pytest -m "us08 or us01"`: con D-1 también corregido (E8), 72 passed y 12 skipped; sin correcciones, US-01 da 39 passed y los mismos 12 skipped. AC4-006 pasa |
| E8 | Copia del scratchpad con un `GroupAdmin` propio: nombre de solo lectura y sin borrar para los grupos de `Rol` | Renombrar: `302` y el nombre sigue «Administrador». Borrar: `403`. Borrar en lote con la acción `delete_selected`: `403`. Un grupo que no es de `Rol` se sigue borrando en lote (`302`). Queda 1 administrador activo. AC6-002 pasa |
| E9 | Ingreso por cada puerta y `GET /` de tres cuentas con dos roles (Validador y Solicitante; Personal de apoyo y Validador; Administrador y Personal de apoyo) | Por una puerta de un rol que tiene: `204` con `HX-Redirect` al panel de esa puerta (`/solicitar/`, `/validador/`, `/apoyo/`, `/configuracion/bloques/`). Por una que no tiene: `200` sin sesión. `GET /` lleva al panel del primer rol en el orden administrador, validador, personal de apoyo, solicitante, cualquiera sea la puerta. El comportamiento cumple AC5; ningún caso de US-08 lo prueba |
| E10 | Anacronismo: `git archive e61af05` con el `.py` de la rama, `src/conftest.py`, `src/utiles_pruebas.py` y `pytest.ini`, y los imports de `UsuarioForm` y `CambioUsuario` envueltos en `try` | La colección no falla. AC4-002, AC5-004 y AC5-005 pasan; los otros 30 fallan porque el panel de cuentas no existe. Sin el `try`, falla la colección de los 33 |
| P1 | `pytest -m us08` tres veces en la copia, con SQLite y por turnos | Las tres: 2 failed (AC4-006, AC6-002) y 31 passed, de 14 a 16 s. Coincide con la última columna del informe, y la mediana de `consultas_db` de cada test es la del CSV en `de79529` |

**Límites del método.**

- Las reproducciones corren en SQLite, que no bloquea filas: E2 muestra la consulta de más, pero no el bloqueo del `FOR UPDATE` en PostgreSQL, y AC6-004 no puede mostrar el interbloqueo que ADR-G-12 deja como riesgo.
- La memoria no se reprodujo fuera del CSV. Las cifras de memoria de C-1 salen de la serie del CSV, cruzadas con US-07 (su E4 midió los +77 KB del panel del validador en `7770bef`).
- E7 mide las tres correcciones juntas; las cifras por test mezclan R-1 y R-2. E5 y E2 sí las separan.
- E10 se hizo en un solo commit anterior (`e61af05`); que AC4-002, AC5-004 y AC5-005 pasen en commits más antiguos no se comprobó.
- La causa del pico transitorio de C-5 no se identificó.

---

## 4. Causas transversales

### C-1. Pantallas de otras historias en la Ejecución (X)

**Qué pasa.** AC1-003, AC3-004, AC5-001 y AC5-003 prueban el acceso por rol abriendo las pantallas de cada rol, que son de otras historias: el asistente y las solicitudes del solicitante, el panel y el historial del validador, los bloques del personal de apoyo y los paneles de bloques y reglas del administrador. Abrirlas es la acción bajo prueba, así que no se pueden mover de fase. Cuando esas pantallas se encarecen, la salud de estos tests baja sin que cambie el código de US-08.

**Tests afectados.** AC1-003 (90), AC3-004 (92), AC5-001 (87), AC5-003 (87).

**Evidencia.** Subidas sobre el objetivo (la mediana de las PASSED), con los saltos que las explican:

| Test | Métrica | Último / objetivo | Subida | Saltos ajenos mayores que la tolerancia | Parte ajena | N |
| --- | --- | --- | --- | --- | --- | --- |
| AC1-003 | `consultas_db` | 62 / 58 | +4 | `7770bef` +2, `5f55e1f` +1, `758fc2d` +1 | 4 de 4 | 90 |
| AC1-003 | `consultas_lectura` | 51 / 47 | +4 | los mismos | 4 de 4 | 90 |
| AC1-003 | `memoria_peak_mb` | 1,2783 / 1,1036 | +178,9 KB | `7770bef` +170,0 KB | 95 % | 90 |
| AC1-003 | `memoria_final_mb` | 0,7405 / 0,7102 | +31,1 KB | `7770bef` +24,0 KB | 77 % | 80 |
| AC3-004 | `consultas_db` | 53 / 52 | +1 | `7770bef` +1 | 1 de 1 | 90 |
| AC3-004 | `consultas_lectura` | 48 / 47 | +1 | `7770bef` +1 | 1 de 1 | 90 |
| AC3-004 | `memoria_peak_mb` | 0,8260 / 0,7258 | +102,6 KB | `7770bef` +97,4 KB | 95 % | 90 |
| AC3-004 | `memoria_final_mb` | 0,4384 / 0,4126 | +26,4 KB | `7770bef` +22,4 KB | 85 % | 80 |
| AC5-001 | `consultas_db` | 86 / 81 | +5 | `7770bef` +3, `5f55e1f` +1, `758fc2d` +1 | 5 de 5 | 90 |
| AC5-001 | `consultas_lectura` | 84 / 79 | +5 | los mismos | 5 de 5 | 90 |
| AC5-001 | `memoria_peak_mb` | 1,5787 / 1,3278 | +256,9 KB | `7770bef` +238,3 KB, `758fc2d` +14,2 KB | 98 % | 90 |
| AC5-001 | `memoria_final_mb` | 1,3538 / 1,2494 | +106,9 KB | `7770bef` +91,0 KB, `758fc2d` +11,6 KB | 96 % | 90 |
| AC5-003 | `consultas_db` | 63 / 59 | +4 | `7770bef` +2, `5f55e1f` +1, `758fc2d` +1 | 4 de 4 | 90 |
| AC5-003 | `consultas_lectura` | 61 / 57 | +4 | los mismos | 4 de 4 | 90 |
| AC5-003 | `memoria_peak_mb` | 0,9967 / 0,8175 | +183,5 KB | `7770bef` +173,0 KB | 94 % | 90 |
| AC5-003 | `memoria_final_mb` | 0,7742 / 0,7411 | +33,9 KB | `7770bef` +25,2 KB | 74 % | 70 |

`7770bef` (PR #65, bloques por área de US-05) toca `agenda/` y `solicitudes/` (calendario, formularios, vistas y `bloques_dia.html`); `5f55e1f` (PR #68, correcciones de US-02) toca `solicitar.html`, `calendar.py`, `services.py` y `views.py` de `solicitudes`; `758fc2d` (PR #69, marcas de tope de US-04) toca `configuracion` y `solicitudes`. Ninguno toca `personas`. AC3-004 no recibe los +1 de `5f55e1f` ni de `758fc2d` porque no abre `/solicitar/`: su +1 de `7770bef` es el del panel del validador, que US-07 midió en su E4 (prefetch de áreas). El +1 de `d7a12ff` (PR #54) en AC1-003 y AC5-003 ya está dentro del objetivo. Los puntajes sin y con ajuste salen de M1 (sección 6).

**Cómo comprobarlo.** Script 12.1 sobre el CSV para cada test y métrica; `git diff --stat <commit>^1 <commit> -- src` para ver que ningún commit toca `personas`; M1 con las etiquetas propuestas.

**Destino.** A.4 en los 4 tests: reescribir la Nota `Ajuste de salud:` con los commits y cifras de la tabla, y poner las etiquetas con los N de la última columna. La Nota heredada nombra `d7a12ff`, que ya no cuenta, y le faltan `5f55e1f` y `758fc2d`. Quitar los ajustes cuando la métrica dé 100 sin ellos.

### C-2. Tramo anacrónico agrandado por los imports del módulo (FP)

**Qué pasa.** El módulo de pruebas importa en el nivel del módulo `UsuarioForm` (`personas.forms`) y `CambioUsuario` (`personas.models`), que nacen en `2aa7fc9` (PR #51). En los 45 commits anteriores falla la colección del archivo entero, y los 33 tests quedan en ERROR, también los que no usan esas clases. qa-1, 8.5 pide importar dentro de la función que las usa. Después hay tramos que sí son inevitables: AC1-006, AC5-001 y AC5-006 esperan la cuenta técnica sin rol y el historial de validación para el administrador, que llegan en `fe9d8f1` (PR #58), y AC4-004 espera `sanciones_de`, que llega en `561bba1` (PR #53, US-12).

**Tests afectados.** Los 33 en los commits 0 a 44; AC4-002, AC5-004 y AC5-005 son los que pasarían (E10). AC1-006, AC4-004, AC5-001 y AC5-006 tienen 13 PASSED en vez de 21.

**Evidencia.** M3: «ERROR src/personas/tests/test_gestion_de_usuarios.py» de `53e9928` a `e61af05`, salvo `e940d8f` y `f357707` (`ImportError: No module named 'oev.settings'`, el proyecto todavía no tenía `oev`). E10: en `e61af05`, con los dos imports envueltos, la colección no falla y AC4-002, AC5-004 y AC5-005 pasan. La salud no cambia, porque la herramienta no puntúa las ERROR; lo que se pierde es historial.

**Cómo comprobarlo.** qa-1, 8.8, punto 4: `git archive` de un commit anterior a `2aa7fc9`, el `.py`, `src/conftest.py`, `src/utiles_pruebas.py` y `pytest.ini` encima, y `pytest -m us08 --collect-only`.

**Destino.** A.2: en `test_gestion_de_usuarios.py`, quitar `from personas.forms import UsuarioForm` y `CambioUsuario` del nivel del módulo, e importarlos dentro de `test_ac2_004_creaciones_simultaneas` (`from personas.forms import UsuarioForm`) y de `test_ac3_005_guardado_sin_cambios` (`from personas.models import CambioUsuario`). El `.md` no cambia. Los tramos de `fe9d8f1` y `561bba1` no llevan destino: la funcionalidad no existía.

### C-3. La lectura del rol de `fe9d8f1` (V)

**Qué pasa.** `fe9d8f1` (PR #58) hace que `es_administrador` sea `is_active and tiene_rol(ADMINISTRADOR)`, en vez de mirar `is_staff`, y que `puede_validar` lo use. Desde ahí, cada vista protegida por `solo_administradores` y cada decisión de rol suma una lectura de `auth_group`. Es un costo que exige US-08 (el panel se abre solo por el rol, AC6 y la cuenta técnica de AC5-006).

**Tests afectados.** AC1-001 (+1 lectura), AC4-005 (+1), AC5-002 (+2), AC5-003 (+2), AC5-004 (+2), AC6-003 (+2), AC6-005 (+3) y AC6-006 (+3). Todos en 100: la mediana de sus 21 PASSED ya cae en el tramo posterior a `fe9d8f1` (13 de 21).

**Evidencia.** Serie de `consultas_db` y `consultas_lectura` (12.1): el salto es igual en las dos y está en `fe9d8f1` en los 8 tests; `consultas_escritura` no cambia.

**Cómo comprobarlo.** Script 12.1 y `git show fe9d8f1 -- src/personas/models.py src/solicitudes/views.py`.

**Destino.** A.4, solo Nota: las `Costo explicado:` heredadas se corrigen en C-4.

### C-4. Lo heredado quedó desactualizado (documental)

**Qué pasa.** Las Notas y Observaciones heredadas son de la auditoría en `d9c19fc`. Desde ahí entraron `0ee34aa`, `5f55e1f`, `758fc2d` y `de79529`, y algunas cifras no coinciden con la medición nueva.

**Tests afectados.** AC1-001, AC1-003, AC1-005, AC3-001, AC3-004, AC4-002, AC4-005, AC4-006, AC5-001, AC5-002, AC5-003, AC5-004, AC6-002, AC6-003, AC6-005 y AC6-006.

**Evidencia.**

- Las 6 Observaciones QA dicen «en `main` (`d9c19fc`)»; el defecto sigue en `de79529` en las 6 (E1 a E5).
- La Observación de AC3-001 dice «de 2 a 3 consultas que no usa, y 1 más» e «Impacto: de 3 a 4 consultas menos por guardado»: E5 y E7 miden 4 menos como administrador y 3 como superusuario, y 3 y 2 al guardar sin cambios. No nombra las lecturas repetidas de `tiene_rol` y de los nombres de grupos (4 y 4 por `POST`).
- La Observación de AC4-002 dice «8 consultas en vez de 7»: E2 mide 6 frente a 5 en un `POST` a la puerta. La diferencia de una consulta es la misma.
- Las 4 Notas `Ajuste de salud:` tienen N y commits de antes de `5f55e1f` y `758fc2d` (C-1).
- `Costo explicado:` de AC5-002 dice +4 y la serie da +2 (69 → 71); la de AC6-006 dice +1 y da +3 (89 → 92). La de AC5-001 dice +2, pero AC5-001 pasa por primera vez en `fe9d8f1` y su serie puntuada no tiene ese salto; sus corridas FAILED anteriores dan +7 (72 → 79 lecturas), porque desde `fe9d8f1` el historial de validación del administrador se muestra en vez de redirigir. Ninguna de las 9 nombra `consultas_db`, que sube igual. Todas terminan con «Si el caso abre el historial de validación, una de las dos lecturas de ese historial es evitable (Observación QA de US-07 AC3-001)», que solo aplica a AC5-002 y AC5-003; los otros 7 no abren el historial.

**Cómo comprobarlo.** E1 a E5; script 12.1 sobre las 9 series; `grep -c historial_validacion` en cada función.

**Destino.** A.1 para las Observaciones (commit y cifras, en cada caso); A.4 para las Notas (texto nuevo en cada caso de la sección 6).

### C-5. Pico transitorio de memoria de +1,88 MB (FP)

**Qué pasa.** En `561bba1` y `d7a12ff`, el pico de memoria de AC1-002, AC1-003 y AC6-006 sube unos 1,88 MB y vuelve en `72ac1e6`. Son los tests que crean cuentas y mandan el correo de acceso. Ningún commit de esa ventana toca `personas`; US-07 vio un pico global parecido (su C-5).

**Tests afectados.** AC1-002, AC1-003 y AC6-006. No cambia su salud: la mediana y el mínimo de las PASSED caen fuera del pico.

**Evidencia.** Serie 12.1: AC1-002 +1878 KB en `561bba1` y −1877 KB en `72ac1e6`; AC1-003 +1878 y −1875; AC6-006 +1877 y −1875. M4: el ruido sobre código idéntico no pasa de 2,74 KB.

**Cómo comprobarlo.** Script 12.1 sobre `memoria_peak_mb` de los tres tests.

**Destino.** B: evidencia para P-1 (test de control vacío por commit) en `../qa-metricas/docs/pendientes-calculo-de-salud.md`.

### C-6. Operativo

**Qué pasa.** La medición no tiene problemas operativos: el CSV no tiene filas de commits fuera de la primera línea de `main` (script 12.3: 0 de 9056). Durante la sesión, otro proceso cambió `docs/tests/us-17-restringir-bloques.md` (11:20:57) y `docs/tests/us-20-modificar-el-formulario-de-check-out.md` (11:21:09), después de tomar la huella; los dos ya tenían cambios sin confirmar al empezar. Hoy `git diff` muestra en ellos, entre otras cosas, la etiqueta `sin_db` en el campo 8 de un caso de cada uno. Este pipeline no escribe en el repositorio fuera de este informe.

**Tests afectados.** Ninguno de US-08.

**Evidencia.** `LC_ALL=C sha256sum -c` sobre la huella de 65 archivos tomada al empezar: 63 iguales, y esos 2 distintos. Los archivos de US-08 (`1-us-08.csv`, el `.md`, el `.py`, `src/conftest.py`, `src/utiles_pruebas.py`) están intactos.

**Cómo comprobarlo.** `git diff -- docs/tests/us-17-restringir-bloques.md docs/tests/us-20-modificar-el-formulario-de-check-out.md`.

**Destino.** Ninguno en US-08: se avisa en el resumen, y quien consuma US-17 y US-20 decide sobre esos cambios.

---

## 5. Defectos reales y observaciones reales menores

### D-1. Los grupos de los roles se pueden renombrar o borrar desde la administración de Django (Media). Caso AC6-002

**Qué pasa.** Desde `2aa7fc9` hasta `de79529`, el superusuario puede renombrar o borrar el grupo Administrador en `/admin/auth/group/`, y quedan 0 administradores activos; la ex administradora pierde el panel. Si se borra el grupo de otro rol, el panel crea la cuenta sin ese rol y avisa igual «Creaste la cuenta…».

**Causa.** La regla del último administrador vive en `Usuario.save` y en la señal `m2m_changed` `_sin_quitar_el_ultimo_administrador` (`personas/models.py`); `personas/admin.py` deja el registro por defecto de `Group`. Borrar el grupo elimina en cascada sus membresías sin `m2m_changed`, y renombrarlo hace que deje de llamarse `Rol.ADMINISTRADOR`. `guardar_usuario` (`personas/services.py`) asigna `Group.objects.filter(name__in=roles)`, que ignora los grupos que no existen.

**Reproducción.** E3 (renombrar, borrar, crear con el grupo Validador borrado). E8 en una copia con la corrección: el caso pasa.

**Corrección.** Registrar un `GroupAdmin` propio que deje `name` de solo lectura y niegue el borrado para los grupos de `Rol` (E8: bloquea renombrar, borrar y borrar en lote, y deja borrar los demás grupos). Si también se quiere cubrir el shell y los `QuerySet.delete()`, señales `pre_delete` y `pre_save` sobre `Group` que rechacen esos cambios.

**Impacto.** Solo el superusuario tiene ese camino y se repara creando el grupo y asignándolo de nuevo; no expone datos. La Observación heredada ya lo dice y propone subir a Alta si el equipo considera pérdida de datos la pérdida de las membresías.

**Destino.** A.1 (Media): la Observación QA heredada sigue; cambiar «`d9c19fc`» por «`de79529`» y agregar a la Corrección que el `GroupAdmin` debe cubrir también la acción de borrado en lote (E8).

### D-2. La reactivación no limpia el bloqueo acumulado mientras la cuenta estaba desactivada (Baja). Caso AC4-006

**Qué pasa.** Desde `2aa7fc9` hasta `de79529`: tras 5 intentos con la clave correcta mientras la cuenta está desactivada, el panel la reactiva y avisa «Puede volver a entrar con su contraseña.», pero la puerta responde `200` con el error genérico hasta que vence el bloqueo de 15 minutos.

**Causa.** `cambiar_estado_de_cuenta` (`personas/services.py`, líneas 151 a 164) solo guarda `is_active`; los intentos de una cuenta desactivada se cuentan igual (US-01 AC4-007) y `_registrar_fallo` (`personas/views.py`, línea 67) fija `bloqueado_hasta`, que nadie limpia.

**Reproducción.** E1. E7: con la opción 2 de ADR-G-17 (poner en 0 `intentos_fallidos` y `bloqueado_hasta` al reactivar), AC4-006 pasa y US-01 sigue igual (39 passed, 12 skipped).

**Corrección.** Depende de ADR-G-17: al reactivar, poner en 0 `intentos_fallidos` y `bloqueado_hasta` y guardarlos con `is_active` (opción 2, la que propone QA), o dejar de contar los intentos de una cuenta desactivada.

**Impacto.** El bloqueo vence solo y no abre ningún acceso, pero el aviso del panel es falso durante 15 minutos (ADR-G-16).

**Destino.** A.1 (Baja): la Observación QA heredada sigue; cambiar «`d9c19fc`» por «`de79529`». A.5: agregar a ADR-G-17 la evidencia de E7 (la opción 2 deja pasar AC4-006 sin cambiar ningún resultado de US-01) para decidirlo.

### D-3. El grupo de roles no se marca como obligatorio (Baja). Caso AC1-001

**Qué pasa.** Desde `2aa7fc9` hasta `de79529`: el nombre y el correo llevan `required`, pero el grupo «Roles» solo dice «Cada rol abre su puerta de ingreso. Se puede tener más de uno.», y «Elige al menos un rol.» aparece recién al enviar.

**Causa.** El `fieldset` de roles de `personas/templates/personas/usuario.html` no tiene texto de obligatorio, y el campo `roles` de `UsuarioForm` es `required=False` (lo valida `clean_roles`).

**Reproducción.** E4.

**Corrección.** Agregar al grupo de roles un texto visible de obligatorio (`aria-required` no es válido en un `fieldset`). Quien lo implemente escribe ese literal en el caso, en el `.md` y en el `.py`.

**Impacto.** Solo de usabilidad. El test no lo detecta porque todavía no hay un texto acordado que afirmar.

**Destino.** A.1 (Baja): la Observación QA heredada sigue; cambiar «`d9c19fc`» por «`de79529`».

### D-4. El error de un rol inexistente trata de usted (Baja). Caso AC1-005

**Qué pasa.** Desde `2aa7fc9` hasta `de79529`: con un rol inexistente, el grupo de roles responde «Escoja una opción válida. Dueño no es una de las opciones disponibles.», el mensaje por defecto de Django, mientras el resto del formulario tutea.

**Causa.** El campo `roles` de `UsuarioForm` (`personas/forms.py`) no define `error_messages["invalid_choice"]`.

**Reproducción.** E4.

**Corrección.** Un mensaje propio, tuteando, y el literal nuevo en AC1-005 (`.md` y `.py`) en el mismo pull request.

**Impacto.** Solo de tono; se ve con un envío manipulado.

**Destino.** A.1 (Baja): la Observación QA heredada sigue; cambiar «`d9c19fc`» por «`de79529`».

### R-1. El `POST` del panel de cuentas arma un formulario que no usa y repite lecturas (Baja). Caso AC3-001

**Qué pasa.** Desde `2aa7fc9` hasta `de79529`, cada `POST` de edición hace 30 consultas, 10 repetidas (E5). El costo es constante desde que nació el panel, así que ningún test baja de 100, pero `consultas_duplicadas` (absoluta, fuera de la salud) da 10 en AC3-001, 12 en AC3-004, 14 en AC3-003 y AC4-001 y 15 en AC6-006.

**Causa.** La vista `usuario` (`personas/views.py`, decorador en la línea 227) arma `UsuarioForm(instance=cuenta, da_admin=da_admin)` en la línea 234, antes de mirar la acción, y lo descarta en los `POST`; ese `__init__` lee `tiene_rol`, las áreas y los nombres de los grupos. Además, `clean_email` (`personas/forms.py`, línea 80, `iexact`) y `validate_unique` del modelo (exacto) revisan los dos el correo. `guardar_usuario` vuelve a preguntar `tiene_rol(ADMINISTRADOR)` de la cuenta, que el formulario ya calculó en `admin_fijo`.

**Reproducción.** E5; E7 con las dos primeras correcciones: 30 → 26 consultas como administrador, 27 → 24 como superusuario, 10 → 7 y 8 → 6 al guardar sin cambios, y 10 → 7 repetidas.

**Corrección.** Armar el formulario de lectura solo en el `GET` (o cuando el `POST` no lo reemplaza) y excluir `email` de `validate_unique`, porque `clean_email` ya lo cubre sin distinguir mayúsculas. Opcional: pasar a `guardar_usuario` el `admin_fijo` del formulario para no volver a leer el rol.

**Impacto.** De 3 a 4 consultas menos por guardado y 3 lecturas repetidas menos; ninguna validación cambia (E7: US-01 y US-08 pasan igual).

**Destino.** A.1 (Baja): actualizar la Observación QA heredada con el commit `de79529`, las cifras de E5 y E7, y los casos que pasan por el mismo `POST` (AC3-002 a AC3-005, AC4-001, AC6-003, AC6-005, AC6-006).

### R-2. Cada ingreso fallido de una cuenta desactivada consulta la regla del último administrador (Baja). Caso AC4-002

**Qué pasa.** Desde `2aa7fc9` hasta `de79529`, cada ingreso fallido de una cuenta desactivada hace la consulta de `impedir_quedar_sin_administrador` (con `FOR UPDATE` en PostgreSQL) aunque la cuenta no sea administradora y su estado no cambie.

**Causa.** `Usuario.save` (`personas/models.py`, líneas 152 y 153) llama a `impedir_quedar_sin_administrador` para toda cuenta inactiva, y `_registrar_fallo` guarda el contador de intentos con `save(update_fields=…)`.

**Reproducción.** E2: 6 consultas frente a 5. E7 con la corrección: 5 frente a 5; AC4-002, 12 → 10.

**Corrección.** Revisar la regla solo cuando cambia el estado: `update_fields` es `None` o incluye `is_active`. Preguntar además si la cuenta tiene el rol costaría otra consulta, así que basta con esa condición.

**Impacto.** Una consulta y un bloqueo de filas menos en cada ingreso fallido de una cuenta desactivada; la regla del último administrador no cambia (E7: AC6-001 a AC6-006 pasan).

**Destino.** A.1 (Baja): actualizar la Observación QA heredada: commit `de79529`, «una consulta más» en vez de «8 consultas en vez de 7», y la Corrección por la condición sobre `update_fields`.

---

## 6. Análisis test por test

### AC1: Creación de usuarios con uno o más roles

#### Caso AC1-001 · Formulario de cuenta

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Defecto real (D-3).
- **Por qué:** el test afirma lo que hoy se puede afirmar (etiquetas, `required` en nombre y correo, una casilla por rol), pero E4 confirma que el grupo de roles no dice que es obligatorio. Sus 4 consultas tienen +1 lectura en `fe9d8f1` (C-3), ya dentro del objetivo.
- **Observaciones de la prueba:** el oráculo no puede detectar D-3 hasta que exista un literal acordado (lo dice la Observación).
- **Qué hacer:**
  - A.1 (D-3): la Observación QA (Baja) sigue; cambiar «`d9c19fc`» por «`de79529`».
  - A.4: corregir la Nota `Costo explicado:`: «`consultas_db` y `consultas_lectura` +1 en `fe9d8f1`…», sin la frase del historial de validación, que este caso no abre.
- **¿Se descarta con certeza?:** sí. E4 reproduce el formulario de `de79529`.

#### Caso AC1-002 · Creación con un rol

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** 26 consultas, 4 de ellas escrituras, sin ningún salto en 21 commits. El pico de +1878 KB en `561bba1` y `d7a12ff` vuelve en `72ac1e6` y no toca la salud (C-5).
- **Observaciones de la prueba:** ninguna. ADR-08-02 cubre el supuesto del correo de acceso.
- **Qué hacer:**
  - B (C-5): evidencia para P-1.
- **¿Se descarta con certeza?:** sí.

#### Caso AC1-003 · Creación con varios roles

- **Salud:** 90. `consultas_db` 86, `consultas_lectura` 83, `memoria_peak_mb` 40, `memoria_final_mb` 87. Con los ajustes propuestos: 99 (99, 98, 94 y 97).
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** con la sesión de la cuenta nueva abre `/validador/` y `/solicitar/`. De 58 a 62 consultas por `7770bef` (+2), `5f55e1f` (+1) y `758fc2d` (+1), y +170 KB de pico y +24 KB de memoria final en `7770bef`; ninguno toca `personas` (C-1). El +1 de `d7a12ff` ya está en el objetivo. También tiene el pico transitorio de C-5.
- **Observaciones de la prueba:** `Usuario.objects.get` y `cliente(cuenta)` están en Ejecución, porque la cuenta nace ahí; es un costo constante que no se puede mover.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90`, porque 4 de 4 consultas de la subida vienen de `7770bef`, `5f55e1f` y `758fc2d`; `memoria_peak_mb:sum_90`, porque 170,0 de 178,9 KB son de `7770bef` (95 %, tope 90); `memoria_final_mb:sum_80`, porque 24,0 de 31,1 KB son de `7770bef` (77 %). Reescribir la Nota de ajuste con estas cifras y commits; la heredada tenía `memoria_final_mb:sum_60` y nombraba `d7a12ff`.
  - B (C-5): evidencia para P-1.
- **¿Se descarta con certeza?:** sí para las consultas y el pico: cada salto cae en un commit ajeno y M4 descarta el ruido. La memoria final conserva 7 KB sin salto que la explique, que el tope 90 deja restar.

#### Caso AC1-004 · Datos faltantes

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** 4 consultas y ninguna escritura en todos los commits: los envíos inválidos no guardan nada, que es lo que afirma el caso.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC1-005 · Rol inexistente o reservado

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Defecto real (D-4).
- **Por qué:** el rechazo funciona (12 consultas, ninguna escritura), pero el literal que afirma es el mensaje por defecto de Django en usted; E4 lo reproduce.
- **Observaciones de la prueba:** el oráculo copia el literal actual; cuando se corrija D-4, el literal nuevo va al `.md` y al `.py` en el mismo pull request (lo dice la Observación).
- **Qué hacer:**
  - A.1 (D-4): la Observación QA (Baja) sigue; cambiar «`d9c19fc`» por «`de79529`».
- **¿Se descarta con certeza?:** sí. E4.

#### Caso AC1-006 · Gestión restringida al administrador

- **Salud:** 100.
- **Resultado:** pasa en 13 de 66 commits, desde `fe9d8f1`; de `2aa7fc9` a `9d2b77c` fallaba con `AssertionError: técnica`, porque la cuenta técnica sin rol entraba al panel por `is_staff` (C-2).
- **Veredicto:** Sano.
- **Por qué:** desde `fe9d8f1` el panel lo abre solo el rol, y el test pasa con 60 consultas sin saltos; las corridas fallidas anteriores (106 consultas) no puntúan.
- **Observaciones de la prueba:** ventana de 13 PASSED, suficiente para un objetivo asentado.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí.

### AC2: Correo único en el sistema

#### Caso AC2-001 · Correo ya registrado

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** 5 consultas estables; el rechazo sale de `clean_email` antes de cualquier escritura.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC2-002 · Correo con mayúsculas o espacios

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** 10 consultas estables y ninguna escritura; `clean_email` compara con `iexact` y `Usuario.save` guarda el correo en minúsculas, así que ninguna variante crea otra cuenta.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC2-003 · Correo de una cuenta desactivada

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** 5 consultas, las mismas que AC2-001: la cuenta desactivada cuenta igual para `clean_email`, que no filtra por `is_active`.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC2-004 · Creaciones simultáneas

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** 5 consultas (3 escrituras) estables; el guardado del formulario ya validado cae en el `IntegrityError` que `guardar_usuario` convierte en «Ya hay una cuenta con ese correo.».
- **Observaciones de la prueba:** la simultaneidad se simula en secuencia: el formulario se valida en el Setup y la cuenta que gana la carrera se crea antes de guardarlo (ADR-G-12). Es el único test que usa `UsuarioForm` (C-2).
- **Qué hacer:**
  - A.2 (C-2): importar `UsuarioForm` dentro de esta función, no en el nivel del módulo.
- **¿Se descarta con certeza?:** sí.

### AC3: Edición de usuarios

#### Caso AC3-001 · Edición de nombre, correo y roles

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Defecto real (R-1).
- **Por qué:** es el caso que lleva R-1: 39 consultas y 10 duplicadas desde `2aa7fc9`, sin saltos, así que la salud no baja; E5 y E7 muestran que 4 de esas consultas y 3 de las repetidas sobran.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.1 (R-1): la Observación QA (Baja) sigue; actualizarla como dice R-1 (commit, cifras de E5 y E7, casos que pasan por el mismo `POST`).
- **¿Se descarta con certeza?:** sí. E5 en `de79529` y E7 en la copia corregida.

#### Caso AC3-002 · Edición con datos inválidos

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** 13 consultas y 4 duplicadas estables; los envíos inválidos repiten el formulario de lectura de R-1 (E7: 10 consultas y 1 duplicada con la corrección), sin escrituras.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada (R-1 se atiende en AC3-001).
- **¿Se descarta con certeza?:** sí.

#### Caso AC3-003 · Cambio a un correo en uso

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** 40 consultas y 14 duplicadas, sin saltos: dos `POST` (el correo ajeno y el propio) que repiten las lecturas de R-1 (E7: 33 consultas con la corrección).
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada (R-1 se atiende en AC3-001).
- **¿Se descarta con certeza?:** sí.

#### Caso AC3-004 · Cambio de roles y acceso

- **Salud:** 92. `consultas_db` 96, `consultas_lectura` 96, `memoria_peak_mb` 49, `memoria_final_mb` 83. Con los ajustes propuestos: 99 (100, 100, 95 y 97).
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** abre `/validador/` antes del cambio, que se renderiza, y `/apoyo/` después. La única subida es de `7770bef`: +1 consulta (52 → 53, la del panel del validador) y +97,4 KB de pico y +22,4 KB de memoria final (C-1). Sus 12 duplicadas vienen del `POST` de R-1 y no cambian.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90`, porque 1 de 1 consulta de la subida viene de `7770bef`; `memoria_peak_mb:sum_90`, porque 97,4 de 102,6 KB son de `7770bef` (95 %); `memoria_final_mb:sum_80`, porque 22,4 de 26,4 KB son de `7770bef` (85 %). Reescribir la Nota de ajuste; la heredada tenía `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_50`.
- **¿Se descarta con certeza?:** sí. El salto es uno solo y en un commit que no toca `personas`; US-07 lo reprodujo en su E4.

#### Caso AC3-005 · Guardado sin cambios

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** 19 consultas sin escrituras y sin saltos; con la corrección de R-1 serían 16 (E7). Es el único test que usa `CambioUsuario` (C-2).
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.2 (C-2): importar `CambioUsuario` dentro de esta función, no en el nivel del módulo.
- **¿Se descarta con certeza?:** sí.

### AC4: Desactivación de cuentas sin pérdida de historial

#### Caso AC4-001 · Desactivación y reactivación

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** 61 consultas; −1 consulta y −10 KB de pico en `0ee34aa` (PR #67, correcciones de US-01 en el ingreso), una mejora que fija el objetivo por mínimo especial. Las 14 duplicadas son las del `POST` de R-1.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC4-002 · Ingreso con cuenta desactivada

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2. E10 muestra que en `e61af05` también pasaría.
- **Veredicto:** Defecto real (R-2).
- **Por qué:** es el caso que lleva R-2: 12 consultas, 2 de ellas escrituras del contador de intentos, cada una con la consulta de la regla del último administrador (E2); con la corrección, 10 (E7).
- **Observaciones de la prueba:** el criterio dice «por ninguna puerta» y el caso prueba dos (la de solicitante y la de validación); las otras dos responden igual porque usan la misma vista `entrar`.
- **Qué hacer:**
  - A.1 (R-2): la Observación QA (Baja) sigue; actualizarla como dice R-2.
- **¿Se descarta con certeza?:** sí. E2 en `de79529` y E7.

#### Caso AC4-003 · Pérdida del acceso con sesión abierta

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** 29 consultas y 8 duplicadas, sin saltos; la desactivación pasa por el `POST` del panel (R-1: 26 con la corrección) y la siguiente acción de la cuenta redirige al ingreso.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC4-004 · Conservación de reservas e historial

- **Salud:** 100.
- **Resultado:** pasa en 13 de 66 commits, desde `fe9d8f1`; antes, `NoReverseMatch: sanciones_de` en `2aa7fc9` y `be6edc7` (llega en `561bba1`) y `assert ('#1' in '')` de `561bba1` a `9d2b77c`, porque el historial redirigía al administrador (C-2).
- **Veredicto:** Sano.
- **Por qué:** 36 consultas; +1 en `287be7d` (PR #61, auditoría de US-12 en la ficha de sanciones), ya absorbido por la mediana. E6 muestra que `#<id>` y el nombre aparecen solo mientras la solicitud existe, así que el oráculo puede fallar.
- **Observaciones de la prueba:** el criterio habla de «reservas pasadas» y el Setup usa una solicitud rechazada, que no es una reserva; ADR-08-02 fijó qué historiales, no qué solicitudes. `#<id>` se busca como texto en todo el HTML, y `#1` también estaría en `#10`. E6b muestra que una reserva pasada se conserva igual.
- **Qué hacer:**
  - A.2: en el Setup, reemplazar «Solicitante `rosa@uach.cl` con una solicitud rechazada por el administrador.» por «Solicitante `rosa@uach.cl` con una reserva pasada: una solicitud aceptada por el administrador con fecha de hace 7 días.» (en el `.py`: `estado_validacion=ACEPTADA`, `fecha=timezone.localdate() - timedelta(days=7)` en el mismo `update`). En la Verificación, «La solicitud sigue registrada con su estado y su motivo, sin cambios.» pasa a «La reserva sigue registrada con su estado y su fecha, sin cambios.», y «El historial de validación la sigue mostrando con el nombre de su solicitante.» se comprueba con el enlace `#<id>` del historial (`dom(...).buscar("a")` con el texto exacto), no con una subcadena.
- **¿Se descarta con certeza?:** sí para el resultado actual (E6); la corrección amplía lo que se prueba.

#### Caso AC4-005 · Imposibilidad de eliminar una cuenta

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** 12 consultas; +1 lectura en `fe9d8f1` (C-3), ya dentro del objetivo. `UsuarioAdmin.has_delete_permission` devuelve `False` y el panel no ofrece borrar.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.4: corregir la Nota `Costo explicado:`: «`consultas_db` y `consultas_lectura` +1 en `fe9d8f1`…», sin la frase del historial de validación.
- **¿Se descarta con certeza?:** sí.

#### Caso AC4-006 · Reactivación tras intentos con la cuenta desactivada

- **Salud:** 0 (ninguna PASSED).
- **Resultado:** falla en los 21 commits desde `2aa7fc9`, siempre con «La cuenta reactivada no entra: conserva el bloqueo acumulado mientras estaba desactivada»; antes, C-2. En P1, las 3 corridas fallan.
- **Veredicto:** Defecto real (D-2).
- **Por qué:** el mismo oráculo falla en 21 commits seguidos y E1 lo reproduce fuera de pytest: la reactivación deja `bloqueado_hasta` y la cuenta entra recién a los 15 minutos. E7 muestra que con la opción 2 de ADR-G-17 pasa.
- **Observaciones de la prueba:** ninguna. El oráculo no depende de la opción que se elija (lo dice su Nota).
- **Qué hacer:**
  - A.1 (D-2): la Observación QA (Baja) sigue; cambiar «`d9c19fc`» por «`de79529`». La Nota `Depende de ADR-G-17` sigue.
  - A.5: agregar a ADR-G-17 la evidencia de E7.
- **¿Se descarta con certeza?:** sí. E1.

### AC5: Acceso a pantallas según el rol

#### Caso AC5-001 · Acceso a las pantallas de cada rol

- **Salud:** 87. `consultas_db` 88, `consultas_lectura` 87, `memoria_peak_mb` 27, `memoria_final_mb` 69. Con los ajustes propuestos: 99 (99, 99, 93 y 97).
- **Resultado:** pasa en 13 de 66 commits, desde `fe9d8f1`; de `2aa7fc9` a `9d2b77c` fallaba con `(Rol.ADMINISTRADOR, 'historial_validacion')`, porque el administrador no entraba al historial (C-2).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** abre las 8 pantallas de los cuatro roles y el historial para el administrador. De 81 a 86 consultas por `7770bef` (+3), `5f55e1f` (+1) y `758fc2d` (+1); +238,3 KB de pico en `7770bef` y +14,2 KB en `758fc2d`, y +91,0 y +11,6 KB de memoria final (C-1). Es el test con más pantallas de otras historias, y por eso el de mayor subida.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90`, porque 5 de 5 consultas de la subida vienen de `7770bef`, `5f55e1f` y `758fc2d`; `memoria_peak_mb:sum_90`, porque 252,5 de 256,9 KB son de `7770bef` y `758fc2d` (98 %); `memoria_final_mb:sum_90`, porque 102,6 de 106,9 KB son de esos dos commits (96 %). Reescribir la Nota de ajuste; la heredada tenía `consultas_db:sum_70`, `consultas_lectura:sum_70` y `memoria_final_mb:sum_80`.
  - A.4: quitar la Nota `Costo explicado:` (+2 en `fe9d8f1`): la serie que puntúa empieza en `fe9d8f1`, y las corridas fallidas anteriores dan +7 porque el historial del administrador empezó a mostrarse.
- **¿Se descarta con certeza?:** sí. Los tres commits no tocan `personas` y M4 descarta el ruido de memoria.

#### Caso AC5-002 · Bloqueo de pantallas ajenas

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** 71 consultas, todas lecturas: 69 hasta `fe9d8f1` y +2 ahí (C-3). Las pantallas ajenas redirigen sin renderizarse, así que los commits de C-1 no la mueven.
- **Observaciones de la prueba:** ninguna. ADR-08-02 cubre el historial de validación del administrador.
- **Qué hacer:**
  - A.4: corregir la Nota `Costo explicado:`: «`consultas_db` y `consultas_lectura` +2 en `fe9d8f1`» en vez de «+4»; la frase del historial sí aplica.
- **¿Se descarta con certeza?:** sí.

#### Caso AC5-003 · Usuario con varios roles

- **Salud:** 87. `consultas_db` 86, `consultas_lectura` 86, `memoria_peak_mb` 16, `memoria_final_mb` 86. Con los ajustes propuestos: 99 (99, 99, 92 y 96).
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** con una cuenta Validador y Solicitante abre las 8 pantallas; renderiza las 4 suyas. Sobre el objetivo de 59, +2 en `7770bef`, +1 en `5f55e1f` y +1 en `758fc2d`; +173 KB de pico y +25,2 KB de memoria final en `7770bef` (C-1). Los +2 de `fe9d8f1` (C-3) y el +1 de `d7a12ff` ya están en el objetivo.
- **Observaciones de la prueba:** falso negativo del criterio: AC5 dice que una cuenta con varios roles «llega al panel de la puerta por la que entró» y que en la raíz `/` va al panel del primero de sus roles por prioridad (ADR-G-10). Ningún caso de US-08 lo prueba; US-01 AC3-007 lo prueba solo por la puerta de solicitante. E9 muestra que el código lo cumple.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90`, porque 4 de 4 consultas de la subida vienen de `7770bef`, `5f55e1f` y `758fc2d`; `memoria_peak_mb:sum_90`, porque 173,0 de 183,5 KB son de `7770bef` (94 %); `memoria_final_mb:sum_70`, porque 25,2 de 33,9 KB son de `7770bef` (74 %). Reescribir la Nota de ajuste; la heredada tenía `consultas_db:sum_60`, `consultas_lectura:sum_60` y `memoria_final_mb:sum_60`.
  - A.4: corregir la Nota `Costo explicado:`: «`consultas_db` y `consultas_lectura` +2 en `fe9d8f1`»; la frase del historial sí aplica.
  - A.2: caso nuevo AC5-007 «Puerta de ingreso y raíz de una cuenta con varios roles». Setup: área activa `"Decanatura"` y cuenta con los roles Validador y Solicitante, sin sesión. Ejecución: ingresar por `/validacion/entrar/` y realizar `GET /`; con otro cliente, ingresar por `/solicitante/entrar/` y realizar `GET /`. Verificación: el ingreso por `/validacion/entrar/` responde `204` con `HX-Redirect: /validador/`; el ingreso por `/solicitante/entrar/` responde `204` con `HX-Redirect: /solicitar/`; en los dos clientes, `GET /` redirige con `302` a `/validador/`. Teardown: cerrar sesión de ambos clientes y eliminar la cuenta y el área.
- **¿Se descarta con certeza?:** sí para la salud. La memoria final conserva 8,7 KB sin salto que la explique, que el ajuste de 70 deja restar.

#### Caso AC5-004 · Acciones protegidas por rol

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2. E10 muestra que en `e61af05` también pasaría.
- **Veredicto:** Sano.
- **Por qué:** 14 consultas sin escrituras, con +2 lecturas en `fe9d8f1` por la lectura del rol (C-3); ninguna acción protegida llega a escribir.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.4: corregir la Nota `Costo explicado:`: «`consultas_db` y `consultas_lectura` +2 en `fe9d8f1`…», sin la frase del historial de validación.
- **¿Se descarta con certeza?:** sí.

#### Caso AC5-005 · Ingreso por la puerta de otro rol

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2. E10 muestra que en `e61af05` también pasaría.
- **Veredicto:** Sano.
- **Por qué:** de 13 a 10 consultas y −14 KB de pico en `0ee34aa` (PR #67, correcciones del ingreso de US-01), una mejora ajena que fija el objetivo por mínimo especial; 1 escritura, la del intento fallido.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC5-006 · Cuenta técnica sin rol

- **Salud:** 100.
- **Resultado:** pasa en 13 de 66 commits, desde `fe9d8f1`; de `2aa7fc9` a `9d2b77c` fallaba con `AssertionError: Administrador`, porque la cuenta `is_staff` entraba al panel (C-2).
- **Veredicto:** Sano.
- **Por qué:** 17 consultas sin saltos desde que `fe9d8f1` separó la cuenta técnica del rol; las corridas fallidas anteriores (19 consultas) no puntúan.
- **Observaciones de la prueba:** prueba lo que el código llama AC11, que ADR-08-03 (Propuesto) todavía no decidió si es criterio de US-08; el caso está en AC5 y su criterio sí lo cubre («a ninguna pantalla de rol»).
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí.

### AC6: Al menos un administrador activo

#### Caso AC6-001 · Desactivación del último administrador

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** 6 consultas sin escrituras ni saltos: los dos caminos (el servicio y el guardado directo de la cuenta, como lo haría la administración de Django) se rechazan en `impedir_quedar_sin_administrador` antes de escribir.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC6-002 · Retiro del rol al último administrador

- **Salud:** 0 (ninguna PASSED).
- **Resultado:** falla en los 21 commits desde `2aa7fc9`, siempre con «Se pudo renombrar el grupo Administrador»; antes, C-2. En P1, las 3 corridas fallan.
- **Veredicto:** Defecto real (D-1).
- **Por qué:** el oráculo falla en la primera de sus dos comprobaciones (renombrar) en 21 commits seguidos; E3 confirma también la segunda (borrar) y el efecto sobre los demás roles. E8 muestra que con un `GroupAdmin` propio pasa.
- **Observaciones de la prueba:** ninguna. La parte del panel y del formulario de usuario de `/admin/` pasa; lo que falla es solo el camino de los grupos.
- **Qué hacer:**
  - A.1 (D-1): la Observación QA (Media) sigue; actualizarla como dice D-1.
- **¿Se descarta con certeza?:** sí. E3.

#### Caso AC6-003 · Desactivación con otro administrador

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** 23 consultas; +2 lecturas en `fe9d8f1` (C-3) por la decisión de rol en el panel. La desactivación se permite y escribe 2 filas (cuenta y registro de cambios).
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.4: corregir la Nota `Costo explicado:`: «`consultas_db` y `consultas_lectura` +2 en `fe9d8f1`…», sin la frase del historial de validación.
- **¿Se descarta con certeza?:** sí.

#### Caso AC6-004 · Bajas simultáneas de administradores

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** 15 consultas estables; la segunda baja choca con `impedir_quedar_sin_administrador` y queda un administrador activo.
- **Observaciones de la prueba:** la concurrencia se simula en secuencia (ADR-G-12, Aceptado); el interbloqueo posible con dos `FOR UPDATE` en PostgreSQL no se puede ver en esta prueba ni en SQLite.
- **Qué hacer:** Nada (el riesgo ya está en ADR-G-12).
- **¿Se descarta con certeza?:** sí para lo que prueba; el riesgo de concurrencia real queda fuera de su alcance por decisión.

#### Caso AC6-005 · Autodesactivación y retiro del propio rol

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** 27 consultas sin escrituras, la mayor subida de C-3 junto con AC6-006 (+3 lecturas en `fe9d8f1`). Los intentos sobre la propia cuenta se rechazan sin guardar nada.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.4: corregir la Nota `Costo explicado:`: «`consultas_db` y `consultas_lectura` +3 en `fe9d8f1`…», sin la frase del historial de validación.
- **¿Se descarta con certeza?:** sí.

#### Caso AC6-006 · Asignación del rol de administrador

- **Salud:** 100.
- **Resultado:** pasa en 21 de 66 commits, desde `2aa7fc9`; antes, C-2.
- **Veredicto:** Sano.
- **Por qué:** el test más caro de la historia: 92 consultas y 15 duplicadas, por los varios `POST` de R-1 (E7: 81 con la corrección); +3 lecturas en `fe9d8f1` (C-3). Tiene el pico transitorio de C-5.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.4: corregir la Nota `Costo explicado:`: «`consultas_db` y `consultas_lectura` +3 en `fe9d8f1`» en vez de «+1», sin la frase del historial de validación.
  - B (C-5): evidencia para P-1.
- **¿Se descarta con certeza?:** sí.

---

## 7. Salud global recalculada

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (sin correcciones, qa-2, 2.2) | 33 | 93 |
| Reproducción M1 | 33 | 92,61 (igual; el informe redondea) |
| Referencia: con los ajustes heredados del `.md` | 33 | 93,70 |
| Previsión tras el consumo: ajustes de C-1 en 4 tests (no hay `sin_implementacion` ni `posible_falso_positivo`) | 33 | 93,82 |
| Sin C-1 completo (los ajustes de los 4 tests en `sum_100`) | 33 | 93,94 |

C-2, C-3 y C-5 no se pueden quitar porque no cambian ninguna salud: C-2 está en filas ERROR, C-3 ya está en el objetivo y C-5 queda fuera de la mediana y del mínimo. Como referencia, sin la memoria (las dos métricas fuera del promedio) la reproducción da 93,61, y con D-1 y D-2 corregidos (AC4-006 y AC6-002 en 100), la previsión subiría a 99,88.

| Test | Salud | Causa restante |
| --- | --- | --- |
| AC1-003, AC3-004, AC5-001, AC5-003 | 99 (100 sin C-1) | la parte de C-1 que el tope 90 deja restar, y 4 a 9 KB de memoria final sin salto que la explique |
| AC4-006 | 0 | D-2 |
| AC6-002 | 0 | D-1 |

**Lo que esto dice de la herramienta.**

- B: evidencia para P-1. El pico transitorio de C-5 (unos 1,88 MB en AC1-002, AC1-003 y AC6-006, de `561bba1` a `d7a12ff`, sin código de `personas` en la ventana) coincide con el pico global de US-07 (su C-5); un test de control vacío por commit lo separaría del código medido.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Destino | Prioridad |
| --- | --- | --- | --- | --- | --- |
| 1 | Impedir renombrar y borrar los grupos de `Rol` (también en lote). Observación QA heredada, con el commit `de79529` y E8 en la Corrección | `us-08-gestion-de-roles-y-usuarios.md`, AC6-002 (código: `personas/admin.py`) | D-1 | A.1 | Media |
| 2 | Ajustes y Notas nuevas: `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb` en `sum_80` (AC1-003, AC3-004), `sum_90` (AC5-001) y `sum_70` (AC5-003), con `7770bef`, `5f55e1f` y `758fc2d` | `us-08-gestion-de-roles-y-usuarios.md`, AC1-003, AC3-004, AC5-001, AC5-003 | C-1 | A.4 | Media |
| 3 | Importar `UsuarioForm` y `CambioUsuario` dentro de las funciones que los usan | `test_gestion_de_usuarios.py`, AC2-004 y AC3-005 | C-2 | A.2 | Media |
| 4 | Caso nuevo AC5-007: puerta de ingreso y raíz `/` de una cuenta con varios roles | `us-08-gestion-de-roles-y-usuarios.md` y `test_gestion_de_usuarios.py`, AC5 | Falso negativo de AC5 (ADR-G-10) | A.2 | Media |
| 5 | Agregar la evidencia de E7 (la opción 2 deja pasar AC4-006 sin cambiar US-01) y decidir | `docs/adr/adr-general.md`, ADR-G-17 | D-2 | A.5 | Media |
| 6 | Limpiar el bloqueo al reactivar. Observación QA heredada, con el commit `de79529` | `us-08-gestion-de-roles-y-usuarios.md`, AC4-006 (código: `personas/services.py`) | D-2 | A.1 | Baja |
| 7 | Texto de obligatorio en el grupo de roles. Observación QA heredada, con el commit `de79529` | `us-08-gestion-de-roles-y-usuarios.md`, AC1-001 (código: `personas/templates/personas/usuario.html`) | D-3 | A.1 | Baja |
| 8 | Mensaje propio, tuteando, para un rol inexistente. Observación QA heredada, con el commit `de79529` | `us-08-gestion-de-roles-y-usuarios.md`, AC1-005 (código: `personas/forms.py`) | D-4 | A.1 | Baja |
| 9 | Actualizar la Observación QA de R-1: commit, cifras de E5 y E7, casos que pasan por el mismo `POST` | `us-08-gestion-de-roles-y-usuarios.md`, AC3-001 | R-1 | A.1 | Baja |
| 10 | Actualizar la Observación QA de R-2: commit, «una consulta más», condición sobre `update_fields` | `us-08-gestion-de-roles-y-usuarios.md`, AC4-002 | R-2 | A.1 | Baja |
| 11 | Reserva pasada en vez de solicitud rechazada, y enlace `#<id>` exacto en el historial | `us-08-gestion-de-roles-y-usuarios.md` y `test_gestion_de_usuarios.py`, AC4-004 | Observación de AC4-004 | A.2 | Baja |
| 12 | Corregir las Notas `Costo explicado:`: agregar `consultas_db`, cifras de AC5-002 (+2) y AC6-006 (+3), quitar la frase del historial salvo en AC5-002 y AC5-003, y quitar la de AC5-001 | AC1-001, AC4-005, AC5-001 a AC5-004, AC6-003, AC6-005, AC6-006 | C-3, C-4 | A.4 | Baja |
| 13 | Evidencia de US-08 para P-1 (pico de C-5) | `../qa-metricas/docs/pendientes-calculo-de-salud.md`, P-1 | C-5 | B | Baja |

---

## 9. Referencias

- **Ciclo QA.** qa-1 (`docs/tests/qa-1-escribir-los-casos-y-las-pruebas.md`), 8.5 (imports en el historial) y 8.8 (colección en el historial); qa-2, 2.2 (informe sin correcciones), 5.4 (correspondencia paso a comentario) y 5.5 (patrones de documento de historia); qa-3, secciones 6 a 11; qa-4 (`docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`); qa-5, 5.1 (prioridades) y 5.3 (forma de la Observación QA).
- **ADR.** ADR-08-01 (quién da y quita el rol de administrador, Aceptado), ADR-08-02 (supuestos de creación de cuentas y de historiales, Aceptado), ADR-08-03 (criterios citados en el código que no están en la historia, Propuesto) en `docs/adr/adr-us-08-gestion-de-roles-y-usuarios.md`; ADR-G-01 (mensaje al ingresar con una cuenta desactivada), ADR-G-10 (puerta de ingreso frente a roles), ADR-G-12 (concurrencia en las pruebas), ADR-G-16 (duración del bloqueo temporal) y ADR-G-17 (intentos de una cuenta desactivada, Propuesto) en `docs/adr/adr-general.md`.
- **Commits de `main`.** `e940d8f` (inicio del repositorio), `f357707` (PR #3), `e61af05` (PR #49, identidad visual), `2aa7fc9` (PR #51, panel de cuentas de US-08), `be6edc7` (PR #52), `561bba1` (PR #53, historial de sanciones de US-12), `d7a12ff` (PR #54, asistente de US-02), `72ac1e6` (PR #50, US-20), `9d2b77c` (PR #57, producción), `fe9d8f1` (PR #58, primer administrador y cuenta técnica de US-08), `50acfac` (PR #59), `287be7d` (PR #61, auditoría de US-12), `eed76db` (PR #64), `7770bef` (PR #65, bloques por área de US-05), `d9c19fc` (PR #66, auditoría de casos), `0ee34aa` (PR #67, correcciones de US-01), `5f55e1f` (PR #68, correcciones de US-02), `758fc2d` (PR #69, marcas de tope de US-04), `de79529` (PR #70, diagramas).
- **Herramienta.** `../qa-metricas/src/domain.js`, `../qa-metricas/config.json` y `../qa-metricas/docs/pendientes-calculo-de-salud.md` (P-1, P-2).
- **Otros informes del ciclo.** `docs/tests/informe_us-07_de79529_conclusiones.md` (C-1 y E4 del panel del validador en `7770bef`; C-5, pico global de memoria).
