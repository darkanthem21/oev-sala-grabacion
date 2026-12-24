# Conclusiones del cruce: informe US-11 (de79529) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-23 |
| Rama | `fix/casos-prueba` (sobre `main` en `de79529`) |
| Informe analizado | `docs/tests/informe_us-11_de79529.md` (29 tests, 66 commits, salud global 100/100, 0 excluidos por etiqueta) |
| Datos crudos | `docs/tests/1-us-11.csv` (8034 líneas con la cabecera, 8033 filas, 20 columnas) |
| Casos documentados | `docs/tests/us-11-historial-de-solicitudes-validador.md` |
| Implementación de las pruebas | `src/solicitudes/tests/test_historial_de_resoluciones.py` |
| Código revisado (solo lectura) | `src/solicitudes/views.py` (`puede_validar`, `_envoltorio_validacion`, `historial_validacion`, `resolucion`, `retirar`, `cancelar`); `src/solicitudes/forms.py` (`HistorialValidacionForm`: `clean`, `filtrar`); `src/solicitudes/models.py` (`SolicitudQuerySet.resueltas`, `con_detalle`; `SolicitudBloque.inicio` y `termino`); `src/solicitudes/admin.py` (`SolicitudAdmin`, `DeSolicitudResueltaAdmin`, `SolicitudBloqueAdmin`, `AcompananteAdmin`); `src/solicitudes/templates/solicitudes/historial_validacion.html`, `_tabla_resoluciones.html` y `resolucion.html`; `src/agenda/admin.py` (`BloqueAdmin`, `BloqueoAdmin`); `src/agenda/models.py` (`Bloque`); `src/agenda/services.py` (`cambiar`); `src/personas/models.py` (`tiene_rol`, `es_administrador`); `src/conftest.py` (fases y conteo de consultas) y `src/utiles_pruebas.py` (`dom`, `cliente`, `control_de`) |
| Motor de salud revisado | `../qa-metricas`: `src/domain.js` y `config.json` |
| Heredado del ciclo anterior | 0 Observaciones QA; 0 Notas `Ajuste de salud:`, 0 `Posible falso positivo:`, 0 `Costo explicado:`, 0 `Depende de ADR` |
| Supuestos | (1) Historia US-11; `de79529` es a la vez el nombre del único informe de la herramienta para US-11, su «Último commit», el último commit del CSV y `HEAD` de `main`. El documento de casos y el `.py` vienen de `765ae75`, en esta rama. (2) Las reproducciones corren en SQLite (`DB_ENGINE=sqlite3`) en copias del scratchpad; la herramienta midió con PostgreSQL. P1 dio en los 29 tests las mismas consultas que el CSV en `de79529`; la memoria absoluta no se reproduce, y E7 compara copias de tres commits en la misma máquina. (3) `fe9d8f1` (PR #58, US-08) cuenta como código de otra historia (X) aunque toca `solicitudes/views.py`: cambia la regla de quién es administrador. Su costo en el historial ya es parte de R-2 del informe de US-07 (A.1 en US-07 AC3-001) y aquí no se repite como Observación QA. (4) `e61af05` (PR #49) y `0190b2b` (PR #55) tocan las plantillas del historial, pero son cambios de interfaz de todo el sitio: cuentan como X. (5) `consultas_duplicadas` es una métrica absoluta que la herramienta muestra pero no promedia en la salud del test. (6) D-1 se asigna a AC4-005 porque es el caso que impide cambiar el registro desde `/admin/` a través de lo que la solicitud apunta; el `Bloque` de la agenda no es parte de la solicitud, pero sus horas son las que muestra el registro (AC2). (7) El árbol tiene cambios sin confirmar que no son de este pipeline (`docs/adr/`, diagramas y varios `.md` de `docs/tests/`); se leyeron como están, incluidos ADR-G-18 y ADR-G-23 |

Este documento es la única salida del pipeline 3. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta: cada hallazgo lleva su destino y lo aplica el pipeline 4 (`docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`).

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-6)
5. Defectos reales (D-1) y observaciones reales menores (ninguna)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-11? Un **falso positivo de salud** es una métrica baja que no se debe a US-11: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Los veredictos y los destinos son los del pipeline 3 del ciclo QA (`docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, sección 10). Cada punto de «Qué hacer» empieza con su destino: A.1 Observación QA, A.2 corrección por código, A.3 `posible_falso_positivo`, A.4 Nota y ajuste de salud, A.5 ADR, A.6 informe rezagado, B pendientes de la herramienta.

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n, con su tipo: FP, X, V, documental u operativo) y cada test las cita. Los defectos reales son D-n y las observaciones reales menores R-n (sección 5).

---

## 2. Resumen

1. **De los 29 tests, 28 son Sanos y 1 es Defecto real.** El Defecto real es AC4-005, por D-1. Ningún test es Resultado real con salud FP, Resultado real con costo necesario, No implementado ni Posible FP del resultado.
2. **Hay un defecto real: editar un bloque de la jornada en `/admin/` cambia el horario de resoluciones ya registradas.** D-1 (Media, AC4-005): `BloqueAdmin` deja editar en el lugar el horario de un bloque que usan solicitudes resueltas, y el registro y el detalle leen las horas del bloque en vivo. E3 lo reproduce en `de79529`: la resolución de `#E` pasa de «09:40–11:10» a «09:45–11:05» sin que la fila de la solicitud cambie. El panel de la agenda (`agenda.services.cambiar`) no edita en el lugar para que «las reservas que ya pasaron sigan diciendo la hora que tuvieron», y E3b confirma que por esa vía el registro conserva su hora. AC4-005 pasa porque solo prueba los bloques y los acompañantes de la solicitud, que `admin.py` sí protege.
3. **La salud no baja en ningún test, y ningún cambio viene de una regresión de US-11.** El cambio mayor es X: desde `fe9d8f1` (PR #58, US-08), `puede_validar` y `_envoltorio_validacion` leen dos veces el rol Administrador. Eso suma +2 consultas y 1 repetida por página dibujada, y +1 consulta por petición que no dibuja página. La mediana lo absorbe, porque 13 de los 23 commits con PASSED son posteriores (C-2). Los dos PR de US-11 en la ventana son `b706282` (PR #48), el primer PASSED de 28 tests, y `e6f50ac` (PR #62), que solo cambia la cabecera `Vary` y no mueve ninguna métrica.
4. **La salud global es 100 en todos los escenarios.** Es 100 en la herramienta, 100,00 en la reproducción M1 y 100,00 la prevista tras el consumo. Sin las métricas de memoria y sin las consultas de `fe9d8f1` también es 100,00. M1 reproduce los 29 tests sin diferencias.
5. **No hay posibles falsos positivos del resultado, pero hay tres correcciones de las pruebas.** Primero, AC1-002 y AC2-004 no comprueban que el retiro y la cancelación del Setup ocurrieron: las dos vistas redirigen igual cuando la acción falla, y el historial mostraría lo mismo. E2 confirma que hoy las dos acciones funcionan. Segundo, ningún caso prueba el historial con htmx, que es el camino de los filtros y de las páginas en la interfaz (E4). Tercero, AC4-001 busca los textos «Editar», «Eliminar» y «Borrar» solo por igualdad exacta.
6. **No hay nada heredado.** El `.md` no tiene Observaciones QA, ni Notas del QA, ni etiquetas del campo 8: las Notas son el contexto del autor. Dos documentos quedaron atrasados (C-5). La Nota de AC1-003 cita ADR-G-22, cuyo punto sobre el Administrador lo reemplaza ADR-G-23 (US-11b Administrador). ADR-G-19 dice que US-11 no tiene documento de casos.
7. **La medición no tiene riesgos operativos.** El CSV no tiene filas ajenas a la primera línea de `main` (script 12.3: 0 de 8033). La huella de 184 archivos se verificó antes de escribir este informe y se vuelve a verificar al cerrar (C-6). El pico transitorio de memoria de C-3 no se reproduce fuera del runner y no cambia ninguna salud.

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación en Python del motor de `../qa-metricas` (`src/domain.js` y `config.json`) sobre los 66 commits de la primera línea de `main`. Separa filas propias de muestras copiadas, toma el mínimo en tiempos y la mediana en lo demás. Calcula el objetivo por mediana, o por mínimo especial con persistencia 2, más la tolerancia, el límite cero con `ESCALA_RELATIVA`, el puntaje, los ajustes y el promedio | 29 de 29 saludes iguales al informe, todas 100. La global da 100,00. El `.md` no trae etiquetas del campo 8, así que no hay exclusiones. `sin_db` es falso en los 29 tests. Pasan en 23 de 66 commits desde `b706282`, salvo AC1-003, que pasa en 13 desde `fe9d8f1` |
| M2 | Serie por commit de cada métrica (12.1, sin las muestras copiadas) y clasificación de cada salto con `git show --stat` | **Consultas:** iguales de `b706282` a `9d2b77c`: 8 por carga del historial, 9 con un filtro de área o de validador. En `fe9d8f1` (#58, US-08) suben +2 consultas y +1 repetida por cada página dibujada (historial o detalle), y +1 consulta por cada petición que no dibuja página (302 de una cuenta sin rol, 405, 404). Por test: +1 en AC5-004, +2 en AC1-005 y AC5-003, +4 sin repetidas en AC4-002, +4 y 2 repetidas en los tests de dos páginas o dos `GET`, 39 → 49 y +5 repetidas en AC3-009, 20 → 26 y +3 repetidas en AC5-002. Las escrituras son 0 en toda la ventana. AC4-003, AC4-004 y AC4-005 usan `/admin/` y no cambian. **Memoria:** +9 a +27 KB en `e61af05` (#49) en 20 tests; +11 a +27 KB en `0190b2b` (#55) en AC1-004, AC3-004, AC3-007, AC4-001 y AC5-001; +20 a +22 KB en `2aa7fc9` (#51) en AC4-003 y AC4-004. Todos X y absorbidos por la mediana. **Pico transitorio:** +1,83 a +1,84 MB en 25 tests, desde `561bba1` (#53) en AC3-001, AC3-002, AC3-006, AC3-009 y AC4-003 o desde `d7a12ff` (#54) en los demás, que vuelve en `72ac1e6` (#50) (C-3). Ninguna salud baja de 100 |
| M3 | Tramos de resultado por commit con su mensaje de error (12.2) | ERROR en `e940d8f` y `f357707` (`No module named 'oev.settings'`). En los demás commits anteriores a US-11, FAILED: `cannot import name 'Rol'` o falta `solicitudes.models` (`53e9928`, `02652a7`, `435667d`); `Solicitud() got unexpected keyword arguments: 'fecha'` desde `f6ba198` (#19); `NoReverseMatch` de `resolver_solicitud` en `78208b6` (#27); y desde `124ae67` (#28) hasta `b906a21`, `NoReverseMatch` de `historial_validacion` o `historial_resolucion` (AC5-003 a AC5-005). Tres excepciones: AC2-004 falla con `NoReverseMatch` de `cancelar_solicitud` de `124ae67` a `8d11c4c`, antes de `da01bef` (#44, US-03); AC4-003, AC4-004 y AC4-005 fallan por su oráculo desde `124ae67` («La administración ofrece guardar cambios en una resolución», «Código del borrado: 302», «Un bloque de una solicitud resuelta se borró desde /admin/»); AC1-003 falla en el Setup de `124ae67` a `9d2b77c` con «El panel no pudo rechazar la solicitud #1: b''». Primer PASSED en `b706282` (#48) para 28 tests y en `fe9d8f1` (#58) para AC1-003. Ningún test vuelve a fallar después de su primer PASSED |
| M4 | Ruido de memoria sobre código idéntico: 158 pares de fila propia frente a muestra copiada del commit anterior | `memoria_peak_mb`: mediana 0,47 KB, p90 1,30, máximo 2,83. `memoria_final_mb`: mediana 0,50 KB, p90 1,15, máximo 2,73. Ningún par supera 8 KB. Los saltos de M2 son mayores que el ruido. No hay registros del runner (`~/pytest_history_oev_*` no existe) |
| M5 | Lectura completa de los 29 casos del `.md`, las 29 funciones del `.py` y el código de `main` que ejercitan, y script de correspondencia de qa-2, 5.4 | Correspondencia paso a comentario: 29 casos, 0 problemas. Las fases están bien ubicadas. El Setup resuelve por la vía del sistema: el `POST` a `resolver_solicitud` del panel, con `assert` del `200`. La Ejecución es la petición y el parseo de su respuesta con `dom()`, salvo en AC3-009, AC4-003 y AC5-002, que parsean en la Verificación toda la respuesta o la de los detalles. La Verificación no hace peticiones. El reloj se fija con `mock.patch("django.utils.timezone.now")`, así que no hay dependencia de la fecha de ejecución. `_como_solicitante` (retiro y cancelación) no comprueba el resultado de su `POST`. El `src/` de la rama es el de `de79529`: solo difieren las pruebas, `src/conftest.py`, `src/utiles_pruebas.py` y un README |
| E1 | Script Django en `de79529`: consultas de `/validacion/historial/` y del detalle por tipo de cuenta | Validadora: historial `200`, 10 consultas. 3 van a `auth_group`: `IN ('Administrador')` dos veces e `IN ('Validador')` una. Detalle: `200`, 8 consultas, 3 a `auth_group`, 1 repetida. Detalle de un número inexistente: `404`, 5 consultas, 2 a `auth_group`. Administrador por rol: historial `200`, 9 consultas, 2 a `auth_group`, 1 repetida. Sin sesión: `302` a `/validacion/entrar/?next=/validacion/historial/`, 0 consultas. Solicitante: `302`, 4 consultas, 2 a `auth_group` |
| E2 | Retiro y cancelación del Setup de AC1-002 y AC2-004, por las vistas de Mis solicitudes, y cómo los muestra el historial | Retiro: `302` a Mis solicitudes; la solicitud queda `RETIRADA` con `resuelta_en` vacío. Cancelación de una aprobada: `302`; queda `ACEPTADA` con confirmación `CANCELADA` y `cancelada_en` lleno. Retiro de una ya resuelta (la acción falla): también `302` a la misma dirección, y solo cambia el aviso («No se pudo retirar la solicitud #1: ya no está en revisión.»). El historial muestra «Aprobada» tanto en la cancelada como en una aprobada sin cancelar, y no lista la retirada. Las dos acciones funcionan hoy, pero ni el código de respuesta ni el historial dicen si ocurrieron |
| E3 | Edición en `/admin/` del bloque de 09:40 a 11:10 (plantilla del lunes) que usa la solicitud resuelta `#E`, contraste por el servicio del panel y nombre del área | `GET /admin/agenda/bloque/<id>/change/` como la cuenta técnica: `200` con «Guardar», «Guardar y añadir otro» y «Guardar y continuar editando», y los campos `dia`, `inicio`, `termino`, `activo`, `fecha` y `areas`. `POST` con 09:45 a 11:05: `302`, guardado sin errores. El registro y el detalle de `#E` pasan de «09:40–11:10» a «09:45–11:05», y la fila de la solicitud no cambia. E3b, contraste: `agenda.services.cambiar` sobre el último bloque del martes deja inactivo el viejo y crea otro (17:10 a 18:35), y el registro de `#F` sigue en «17:10–18:40». E3c: renombrar el área en `/admin/personas/area/` (`200`, `302`) cambia el registro a «Decanato» |
| E4 | Historial con htmx y con valores manipulados, en `de79529` | Con `HX-Request: true` y `decision=rechazada`: `200` con solo el `<div id="resoluciones">`, sin `<html>`, las filas filtradas y `Vary: HX-Request, HX-History-Restore-Request, Cookie`. Con `HX-History-Restore-Request`: la página entera. `pagina=999` da la última página y `pagina=abc` la primera. `area=abc` da `200` con el error «Escoja una opción válida…» y sin el filtro. Rango invertido: `200` con el error «Tiene que ser igual o posterior a «Resuelta desde».», sin «Hasta» y con «Resuelta desde» aplicado (0 filas). Funciona; ningún caso prueba el camino htmx |
| E5 | Textos de los botones y los enlaces del historial y del detalle | «Cerrar sesión», «Filtrar», «Historial», «Por resolver», «Saltar al contenido», «Volver al historial» y «Volver al panel». Ninguno contiene «Editar», «Eliminar» ni «Borrar» |
| E6 | Administrador por rol frente a una cuenta `is_staff` sin rol, en `9d2b77c` y `fe9d8f1` | `9d2b77c`: el administrador por rol recibe `302` con cuerpo `b''` al resolver y `302` en el historial; la cuenta `is_staff` sin rol, `200` y `200`. `fe9d8f1`: al revés. La ventana de AC1-003 empieza en `fe9d8f1` por la regla de US-08, no por un defecto de US-11 |
| E7 | `pytest` con `QA_MEMORIA=1` de AC1-001, AC1-005, AC3-001, AC4-003 y AC5-004, dos corridas cada uno, en copias de `561bba1`, `d7a12ff` y `72ac1e6` con las pruebas, `conftest.py`, `utiles_pruebas.py` y `pytest.ini` de la rama | AC1-001: pico de 0,445 a 0,447 MB en las tres copias, frente a 2,281 MB del CSV en `d7a12ff`. Ninguna copia reproduce el pico de +1,8 MB. Las consultas son las del CSV (8 en AC1-001) |
| P1 | `pytest -m us11` tres veces en la copia, con SQLite y por turnos | Las tres: 29 passed (7,66 s, 6,48 s y 6,34 s). Coincide con la última columna del informe. Las consultas totales, de lectura, de escritura y repetidas de cada test son las del CSV en `de79529` |

**Límites del método.**

- Las reproducciones corren en SQLite. Las consultas coinciden con el CSV (P1), pero los tiempos y la memoria absoluta no. E7 compara copias de tres commits en la misma máquina, no reproduce los KB del runner.
- La causa del pico transitorio de C-3 no se identificó: no hay registros del runner y E7 no lo reproduce.
- La corrección de D-1 no se midió en una copia. E3 prueba el camino del defecto y E3b el del panel, que ya conserva la hora.
- El camino htmx (E4) se prueba desde el servidor. Lo que hace el navegador con la respuesta (reemplazo de la tabla, dirección con los filtros) no se prueba con pytest (ADR-G-13).

---

## 4. Causas transversales

### C-1. Fallos anteriores al código de US-11 (FP)

**Qué pasa.** En los 43 commits anteriores a `b706282`, los 29 tests dan ERROR o FAILED porque la configuración, los modelos, el panel o el historial todavía no existían. No cuentan para la salud. Hay tres casos particulares:

- AC2-004 falla hasta `da01bef` por la vista de cancelación de US-03 que usa su Setup.
- AC4-003, AC4-004 y AC4-005 fallan por su oráculo desde `124ae67`: la administración ya registraba las solicitudes sin la protección que agregó `b706282`.
- AC1-003 falla en el Setup hasta `9d2b77c` porque un administrador por rol no podía resolver antes de `fe9d8f1` (E6).

**Tests afectados.** Los 29.

**Evidencia.** M3: ERROR en `e940d8f` y `f357707`; FAILED de importación en `53e9928`, `02652a7` y `435667d`; `TypeError … 'fecha'` desde `f6ba198`; `NoReverseMatch` de `resolver_solicitud` en `78208b6`, y de `historial_validacion` o `historial_resolucion` de `124ae67` a `b906a21`. AC1-003 tiene 30 FAILED de Setup con «El panel no pudo rechazar la solicitud #1: b''», de `124ae67` a `9d2b77c`.

**Cómo comprobarlo.** Mensajes de error por commit (12.2) y E6.

**Destino.** Nada. Son filas ERROR y FAILED anteriores al código que prueban, y la herramienta ya no las cuenta. Los FAILED de AC4-003 a AC4-005 antes de `b706282` muestran además que sus oráculos pueden fallar.

### C-2. Lectura repetida de los roles en cada petición desde `fe9d8f1` (X)

**Qué pasa.** Desde `fe9d8f1` (PR #58, US-08), `puede_validar` (`solicitudes/views.py:60`) evalúa `es_administrador` y después `tiene_rol(Rol.VALIDADOR)`, cada uno con su consulta. `_envoltorio_validacion` (`views.py:104`) vuelve a evaluar `es_administrador` al dibujar la página. `tiene_rol` (`personas/models.py:156`) no guarda el resultado. Cada página dibujada suma +2 consultas, dos de ellas idénticas. Cada petición con sesión que no dibuja página suma +1, porque se corta en el decorador (302), en `require_safe` (405) o en `get_object_or_404` (404).

**Tests afectados.** Los 25 que pasan desde `b706282` y abren el historial o el detalle con una cuenta de la aplicación: AC1-001, AC1-002, AC1-004, AC1-005, AC2-001 a AC2-005, AC3-001 a AC3-009, AC4-001, AC4-002 y AC5-001 a AC5-005. AC1-003 lo paga desde su primer PASSED: 10 consultas, 1 repetida. No lo pagan AC4-003, AC4-004 ni AC4-005, que usan `/admin/`.

**Evidencia.** M2: +2 y +1 repetida en los tests de una página, +4 y +2 en los de dos, 39 → 49 y +5 en AC3-009 (cinco cargas), 20 → 26 y +3 en AC5-002 (tres). +2 sin repetidas en AC1-005 y AC5-003 (dos cuentas sin rol), +4 en AC4-002 (cuatro 405) y +1 en AC5-004 (404). E1: el historial hace 10 consultas, y el `SELECT 1 … "auth_group"."name" IN ('Administrador')` aparece dos veces. La mediana lo absorbe, porque 13 de los 23 commits con PASSED son posteriores a `fe9d8f1`: las consultas dan 100 en los 29 tests. La herramienta pone AC3-009 (5 repetidas, 63) y AC5-002 (3, 88) primeros en su lista de consultas duplicadas, que no entra en la salud.

**Cómo comprobarlo.** Serie de `consultas_db` y `consultas_duplicadas` de `9d2b77c` a `fe9d8f1` (12.1) y E1.

**Destino.** Nada en US-11. El costo es R-2 del informe de US-07 (A.1 Baja en US-07 AC3-001), cuyo impacto ya nombra el historial de US-11: con `tiene_rol(Rol.ADMINISTRADOR, Rol.VALIDADOR)` en una sola consulta, el historial queda en 9. No se ajusta, porque las consultas están en 100 (10.3).

### C-3. Pico transitorio de memoria de +1,8 MB (FP)

**Qué pasa.** La memoria pico y la final suben de +1,83 a +1,84 MB en un tramo de uno o dos commits y vuelven a su nivel en `72ac1e6`. No cambia ninguna salud: el tramo queda fuera de la mediana, y solo sube el «Máx. hist.» del informe.

**Tests afectados.** 25. Desde `561bba1`: AC3-001, AC3-002, AC3-006, AC3-009 y AC4-003. Solo en `d7a12ff`: AC1-001, AC1-002, AC1-004, AC2-001 a AC2-005, AC3-003, AC3-004, AC3-005, AC3-007, AC3-008, AC4-001, AC4-004, AC4-005 y AC5-001, AC5-002, AC5-004 y AC5-005. No aparece en AC1-005, AC4-002 ni AC5-003, cuyas peticiones no dibujan una página (302 y 405), ni en AC1-003, que todavía no pasaba.

**Evidencia.** AC1-001: 0,448 MB en `b706282`, 2,281 en `d7a12ff` y 0,448 en `72ac1e6`. E7: 0,445 a 0,447 MB en las copias de `561bba1`, `d7a12ff` y `72ac1e6`, sin el pico. `561bba1` (US-12) y `d7a12ff` (US-02) no tocan el historial. US-09 midió el mismo salto en `0190b2b` y `725d165` (su C-3), y US-08 en `561bba1` y `d7a12ff`.

**Cómo comprobarlo.** Serie de `memoria_peak_mb` de `2aa7fc9` a `0190b2b` (12.1) y E7.

**Destino.** B: evidencia para P-1 (un test de control vacío por commit). El salto no se reproduce sobre el mismo código y cae en commits distintos según la historia, así que viene del proceso de medición y no del código.

### C-4. Memoria de los cambios de interfaz y de la administración de cuentas (X)

**Qué pasa.** Las páginas del historial y del detalle crecen con cambios de interfaz de todo el sitio, y las de `/admin/` con la administración de cuentas de US-08. Parte de esa memoria es el parseo de la respuesta con `dom()`, que el `.py` hace en la Ejecución en 26 tests y en la Verificación en AC3-009, AC4-003 y AC5-002 (C-4 del informe de US-09).

**Tests afectados.** 20 en `e61af05`: los 29 salvo AC1-003, AC1-005, AC4-002 a AC4-005 y AC5-003 a AC5-005. AC1-004, AC3-004, AC3-007, AC4-001 y AC5-001 en `0190b2b`. AC4-003 y AC4-004 en `2aa7fc9`.

**Evidencia.** M2: `e61af05` (identidad visual: CSS, fuentes, `_base_validador.html`, `historial_validacion.css`) suma +9 a +27 KB, desde +9,0 KB en la memoria final de AC3-003 hasta +27,4 KB en la memoria pico de AC1-004. `0190b2b` (auditoría de interfaz: `_tabla_resoluciones.html`, `_base_validador.html`) suma +12,1 a +26,7 KB de memoria pico. `2aa7fc9` (`personas/admin.py`) suma +21,5 KB en AC4-003 y +20,3 KB en AC4-004. M4 da un ruido de 2,83 KB como máximo, así que los saltos son reales. La mediana los absorbe, porque 22, 16 y 21 de los 23 commits con PASSED son posteriores a cada uno. La memoria da 100 en los 29 tests.

**Cómo comprobarlo.** Serie de `memoria_peak_mb` y `memoria_final_mb` (12.1) y `git diff --stat` de cada commit.

**Destino.** Nada. No baja ninguna salud. La decisión sobre la fase del parseo ya la propone el informe de US-09 (A.5); vale igual para este `.py`, que hoy lo ubica en las dos fases.

### C-5. Dos documentos atrasados respecto de ADR-G-23 y del documento de casos (documental)

**Qué pasa.**

- La Nota de AC1-003 apoya su supuesto («todos los validadores» incluye al administrador cuando resuelve) en ADR-G-22. El tercer punto de ADR-G-22 lo reemplaza ADR-G-23 (Aplicado), que divide la historia en US-11a Validador y US-11b Administrador. Con eso el supuesto quedó decidido, y la frase «material para un ADR» sobra.
- ADR-G-19 (Propuesto) dice que «US-11 no tiene documento de casos». Hoy existe `docs/tests/us-11-historial-de-solicitudes-validador.md` (`765ae75`, en esta rama), y sus AC1 a AC5 prueban el historial en sí: filtros, orden, permisos y solo lectura.

**Tests afectados.** AC1-003 (Nota) y, por ADR-G-19, US-07 AC5-006.

**Evidencia.** `docs/adr/adr-general.md`: ADR-G-22 cierra con «El tercer punto de la propuesta … lo reemplaza ADR-G-23», y la tabla de divisiones de ADR-G-23 tiene la fila «US-11 | US-11a Validador; US-11b Administrador». El contexto de ADR-G-19 no cambió desde `d9c19fc`.

**Cómo comprobarlo.** Leer las Notas de AC1-003 y los ADR-G-19, G-22 y G-23.

**Destino.**

- A.2, solo en el `.md`: reescribir la Nota de AC1-003 como «Supuesto: «todos los validadores» incluye al administrador cuando resuelve, porque el administrador también aprueba y rechaza y la resolución queda a su nombre (docs/uso.md, Administración). ADR-G-23 lo confirma: US-11 se divide en US-11a Validador y US-11b Administrador, que consultan el mismo historial.».
- A.5: en el contexto de ADR-G-19, cambiar «US-11 no tiene documento de casos» por «US-11 tiene documento de casos (`docs/tests/us-11-historial-de-solicitudes-validador.md`), y sus AC1 a AC5 prueban el historial en sí». Es el mismo cambio que propone la fila 12 del informe de US-07, así que se aplica una vez.

### C-6. Integridad y filas de la medición (operativo)

**Qué pasa.** El CSV no tiene filas ajenas a la primera línea de `main`, y la huella de los archivos protegidos se verifica antes de escribir y al cerrar.

**Tests afectados.** Ninguno.

**Evidencia.** Script 12.3: 0 de 8033 filas fuera de `main`. Hay 1349 casos con 5 repeticiones por commit, 407 con 2 y 158 con 3. `LC_ALL=C sha256sum -c` sobre 184 archivos (`docs/tests/*.md`, `*.csv`, `docs/adr/*.md`, `src/conftest.py`, `src/utiles_pruebas.py` y los `.py` de `src/`) dio OK antes de escribir este informe.

**Cómo comprobarlo.** Script 12.3 y `LC_ALL=C sha256sum -c` con la huella del scratchpad.

**Destino.** Nada.

---

## 5. Defectos reales y observaciones reales menores

### D-1. Editar un bloque de la jornada en `/admin/` cambia el horario de resoluciones ya registradas (Media). Caso AC4-005

**Qué pasa.** Desde `b706282` hasta hoy, un bloque de la jornada que usan solicitudes resueltas se puede editar en el lugar en `/admin/agenda/bloque/<id>/change/`. Al guardar otro horario, el historial y el detalle de esas resoluciones muestran el horario nuevo, aunque la decisión se tomó sobre el otro. La fila de la solicitud no cambia y el registro no dice que algo cambió. AC4-005 pasa porque solo prueba los bloques y los acompañantes de la solicitud (`SolicitudBloque` y `Acompanante`), que `admin.py` sí protege.

**Causa.** `SolicitudBloque.inicio` y `termino` (`solicitudes/models.py:370` y `374`) son propiedades que leen `self.bloque.inicio` y `self.bloque.termino` en vivo, y `_tabla_resoluciones.html:51` y `resolucion.html:34` las muestran. `BloqueAdmin` (`agenda/admin.py:8`, de `236d796`, PR #6) es un `ModelAdmin` sin restricciones: su comentario dice «RNF 2: quien herede el sistema tiene que poder arreglar una fila mala». El propio proyecto evita este cambio en las otras vías:

- `agenda.services.cambiar` (`agenda/services.py:121`) no edita en el lugar, «así las reservas que ya pasaron siguen diciendo la hora que tuvieron».
- ADR-G-18 pide que un cambio de horario con solicitudes encima pase por la lista de afectadas.
- En el mismo archivo, `BloqueoAdmin` deja corregir una fila, pero no quién ni cuándo.

**Reproducción.** E3, en `de79529`: `GET` de la edición del bloque de 09:40 a 11:10 que usa la solicitud resuelta `#E` responde `200` con «Guardar»; el `POST` con 09:45 a 11:05 responde `302` y guarda. El registro y el detalle de `#E` pasan de «09:40–11:10» a «09:45–11:05», con la solicitud sin cambios. E3b: el mismo cambio por `cambiar` deja el registro de `#F` en «17:10–18:40». E3c: renombrar el área en `/admin/` también cambia el registro («Decanato»), un caso que la Nota de AC5-001 ya deja abierto como «lectura más exigente del criterio».

**Corrección.** En `BloqueAdmin`, dejar `inicio`, `termino`, `dia` y `fecha` de solo lectura cuando el bloque tiene solicitudes (`get_readonly_fields` con `obj.solicitudes_bloques.exists()`). Así se sigue usando el panel de la agenda para cambiar un horario, y `/admin/` conserva la corrección de los bloques sin uso. La alternativa es guardar las horas en `SolicitudBloque` al resolver. Lo elige el ADR de A.5, junto con qué hacer con el nombre del área.

**Impacto.** Afecta a quien valida y debe respaldar una decisión con el registro. Solo se llega por `/admin/`, con la cuenta técnica o un superusuario, y el cambio queda en el registro de cambios de Django del bloque. No se pierden datos de la solicitud. La corrección no cambia el panel de la agenda, que ya conserva la hora.

**Destino.**

- A.1 (Media), en AC4-005.
- A.5, en un ADR general nuevo, «Qué datos de una solicitud resuelta se congelan»: el horario del bloque y el nombre del área. Toca US-11 AC2, AC4 y AC5, el historial del solicitante de US-09 y la administración de la agenda de US-04 (ADR-G-18). Opciones:
  1. Horas de solo lectura en `BloqueAdmin` si el bloque tiene solicitudes.
  2. Guardar las horas en `SolicitudBloque` al resolver.
  3. Aceptar que `/admin/` corrige también lo ya resuelto, y decirlo en `docs/uso.md`.

  Propuesta de QA: la opción 1, y el área como está, con su nombre actual.
- A.2: el paso nuevo de AC4-005 de la sección 6. Vale para las opciones 1 y 2.

No hay observaciones reales menores (R-n): no se encontró ningún costo evitable del código de US-11. La lectura repetida de los roles es de `fe9d8f1` (C-2).

---

## 6. Análisis test por test

### AC1: Resoluciones de todos los validadores

#### Caso AC1-001 · Resoluciones de los dos validadores

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** exige que el conjunto de registros sea exactamente `#A`, `#B`, `#C` y `#D`. Cada validador aprueba una y rechaza otra, así que falla si la vista se limita a la sesión o a una decisión. Hace 8 consultas en `b706282` y 10 desde `fe9d8f1`, con 1 repetida (C-2). La memoria pico es de 441 KB y la final sube 9 KB en `e61af05` (C-4); las dos están en el objetivo.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC1-002 · Solicitudes en revisión y retiradas

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** `#A`, aprobada, es el control, y `#B`, en revisión, debe faltar. Hace 8 consultas, que suben a 10 en `fe9d8f1` (C-2), con 420 KB de pico. E2 confirma en `de79529` que el retiro de `#C` ocurre (`RETIRADA`, sin `resuelta_en`) y que el historial no la lista.
- **Observaciones de la prueba:** el Setup retira `#C` con `_como_solicitante`, que no mira el resultado del `POST`. Si el retiro fallara, `retirar` respondería el mismo `302` (E2), `#C` seguiría en revisión y el caso pasaría igual, sin probar la variante de la retirada.
- **Qué hacer:**
  - A.2: en el `.md`, cambiar el paso del Setup «Sofía retira la solicitud C.» por «Sofía retira la solicitud C, que queda retirada.». En el `.py`, después de `_como_solicitante(sofia, "retirar_solicitud", c)`, agregar `c.refresh_from_db()` y `assert c.estado_validacion == Solicitud.EstadoValidacion.RETIRADA, "Sofía no pudo retirar la solicitud C"`.
- **¿Se descarta con certeza?:** sí para el resultado de hoy (E2) y para la salud. La corrección evita que un cambio futuro en el retiro lo vuelva un falso positivo.

#### Caso AC1-003 · Resoluciones de un administrador

- **Salud:** 100.
- **Resultado:** pasa en 13 de 66 commits, desde `fe9d8f1`. De `124ae67` a `9d2b77c` falla en el Setup con «El panel no pudo rechazar la solicitud #1: b''» (C-1).
- **Veredicto:** Sano.
- **Por qué:** el administrador por rol, sin el rol Validador, rechaza `#A` desde el panel, y el historial debe mostrarla junto a `#B`. Antes de `fe9d8f1`, `puede_validar` exigía `is_staff` y el administrador por rol no podía resolver (E6). Es una dependencia de la regla de US-08, no un defecto de US-11. Paga 10 consultas, 1 repetida, desde su primer PASSED, con 441 KB de pico, sin saltos en su ventana.
- **Observaciones de la prueba:** depende de otra historia (US-08), que decide quién es administrador. Su Nota cita ADR-G-22, cuyo punto sobre el Administrador lo reemplaza ADR-G-23 (C-5).
- **Qué hacer:**
  - A.2 (C-5): reescribir la Nota del autor con el texto de C-5, solo en el `.md`.
- **¿Se descarta con certeza?:** sí. E6 explica el tramo de FAILED, y M1 y P1 reproducen la salud y el resultado.

#### Caso AC1-004 · Historial de varias páginas

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** las 25 resoluciones tienen la misma hora, así que un orden sin desempate repetiría o perdería filas al paginar. `resueltas()` desempata con `-id` y el test sigue `rel="next"` hasta el final. Hace 16 consultas en dos páginas, 20 y 2 repetidas desde `fe9d8f1` (C-2). La memoria pico sube de 1216 KB en `b706282` con +27,4 KB en `e61af05` y +26,7 KB en `0190b2b` (C-4), y está en el objetivo.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC1-005 · Acceso sin sesión o sin rol

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** con tres clientes (sin sesión, solicitante y personal de apoyo) exige que ninguna respuesta sea `200` y que ninguna muestre el motivo. E1 da `302` a la entrada de validación. Hace 6 consultas, y 8 desde `fe9d8f1`, por la consulta extra de `puede_validar` en cada una de las dos cuentas con sesión (C-2), sin repetidas. Ocupa 80 KB, porque ninguna respuesta dibuja una página, y por eso tampoco tiene el pico de C-3.
- **Observaciones de la prueba:** ninguna. El criterio no fija el código de respuesta y el oráculo acepta la redirección o un `403`.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

### AC2: Datos de cada registro

#### Caso AC2-001 · Registro de un rechazo con dos bloques

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** compara con literales de `docs/uso.md` la fecha `05/04/2027`, los dos bloques, la decisión, el motivo y `01/03/2027 10:00`. Los dos bloques detectan un registro que muestre solo el primero. Hace 8 consultas, 10 desde `fe9d8f1` (C-2), con 419 KB de pico y +10,9 KB de memoria final en `e61af05` (C-4). Las horas que compara son las del bloque en vivo (D-1), pero el caso no cambia el bloque, así que su resultado es real.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC2-002 · Registros de una aprobación y un rechazo

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** lee cada registro por su fila. `#A`, aprobada sin motivo, no puede mostrar el motivo de `#B`, y `#B` debe mostrar «Rechazada» con el suyo. Una plantilla que repitiera el último motivo fallaría. Hace 8 consultas, 10 desde `fe9d8f1` (C-2), con 425 KB de pico y +10,3 KB de memoria final en `e61af05`.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC2-003 · Fecha y hora de una resolución nocturna

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** la resolución de las 22:30 del 03/03 en Chile es la 01:30 del 04/03 en UTC, y el envío y la reserva son de otros días. Así el oráculo `03/03/2027 22:30` falla si la plantilla muestra UTC, la fecha de envío o la de la reserva. Hace 8 consultas, 10 desde `fe9d8f1`, con 419 KB de pico y +10,1 KB en `e61af05`.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC2-004 · Aprobada y después cancelada

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`. De `124ae67` a `8d11c4c`, el commit anterior a `da01bef`, falla con `NoReverseMatch` de `cancelar_solicitud`, la vista de US-03 que usa su Setup; de `da01bef` a `b906a21`, con la del historial (C-1).
- **Veredicto:** Sano.
- **Por qué:** el registro debe decir «Aprobada» aunque la reserva se canceló después. La plantilla decide por `estado_validacion` y no por la confirmación. Hace 8 consultas, 10 desde `fe9d8f1`, con 415 KB de pico y +10,4 KB en `e61af05`. E2 confirma que hoy la cancelación ocurre (confirmación `CANCELADA`).
- **Observaciones de la prueba:** depende de la cancelación de US-03 y no comprueba que ocurrió. Si `cancelar` fallara, respondería el mismo `302` (E2), la reserva seguiría aprobada sin cancelar y el registro diría «Aprobada» igual. El oráculo no distingue los dos estados: E2 muestra «Aprobada» en los dos.
- **Qué hacer:**
  - A.2: en el `.md`, cambiar «Sofía cancela la reserva A.» por «Sofía cancela la reserva A, que queda cancelada.». En el `.py`, después de `_como_solicitante(sofia, "cancelar_solicitud", a)`, agregar `a.refresh_from_db()` y `assert a.estado_confirmacion == Solicitud.EstadoConfirmacion.CANCELADA, "Sofía no pudo cancelar la reserva A"`.
- **¿Se descarta con certeza?:** sí para el resultado de hoy (E2) y para la salud. La corrección hace que el caso pruebe siempre la variante que nombra.

#### Caso AC2-005 · Motivo con código HTML

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** exige dos cosas a la vez: que el HTML no contenga `<script>alert('x')</script>` y que el texto visible del registro conserve el motivo tal como se escribió. Un escape doble o un motivo borrado también fallarían. Hace 8 consultas, 10 desde `fe9d8f1`, con 418 KB de pico y +10,9 KB en `e61af05`.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

### AC3: Filtros del historial

#### Caso AC3-001 · Filtro por rango de fechas

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** las tres resoluciones son del 01, 03 y 05 de marzo y las reservas de abril. Un filtro por la fecha de la reserva no mostraría `#B`, y uno sin filtro mostraría las tres. Hace 8 consultas, 10 desde `fe9d8f1`, con 482 KB de pico. El pico transitorio de C-3 empieza aquí en `561bba1`.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC3-002 · Resoluciones en los extremos del rango

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** las resoluciones a las 23:50 y a las 00:10 en Chile caen en otro día en UTC. Así el caso falla si `filtrar` usa UTC o corta «Hasta» a las 00:00. `resuelta_en__date` con la zona de Santiago incluye los dos extremos completos. Hace 8 consultas, 10 desde `fe9d8f1`, con 487 KB de pico y C-3 desde `561bba1`.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC3-003 · Filtro por área académica

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** la solicitante pertenece a las dos áreas, así que un filtro por las áreas de la persona mostraría `#B`. Hace 9 consultas porque el `ModelChoiceField` valida el área, y 11 desde `fe9d8f1` (C-2). La memoria pico es de 435 KB, con +9,0 KB de memoria final en `e61af05`.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC3-004 · Filtro por tipo de decisión

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** prueba los dos valores del filtro, así que un filtro que devolviera siempre las rechazadas fallaría en la segunda carga. Hace 16 consultas en dos `GET`, y 20 con 2 repetidas desde `fe9d8f1`. La memoria pico sube de 556 a 593 KB, con +18,7 KB en `e61af05` y +12,3 KB en `0190b2b` (C-4), y está en el objetivo.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC3-005 · Filtro por validador

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** filtra por Víctor con la sesión de Valeria, así que un filtro que usara la sesión mostraría `#A`. Hace 9 consultas, porque el filtro valida al validador entre quienes han resuelto, y 11 desde `fe9d8f1`, con 437 KB de pico y +9,1 KB en `e61af05`.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC3-006 · Filtros combinados

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** cada solicitud de `#B` a `#E` falla en un solo filtro: área, decisión, validador y rango. Si `filtrar` ignorara cualquiera de los cuatro al combinarlos, aparecería esa fila. Hace 10 consultas, porque valida el área y el validador, y 12 desde `fe9d8f1`. Tiene 508 KB de pico, +11,7 KB de memoria final en `e61af05` y C-3 desde `561bba1`.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC3-007 · Historial filtrado de varias páginas

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** las tres aprobadas son las más antiguas y sin el filtro caerían en la segunda página. Si el enlace `rel="next"` perdiera `decision`, aparecerían ahí. Hace 16 consultas en dos páginas, y 20 con 2 repetidas desde `fe9d8f1`. La memoria pico sube de 1232 a 1293 KB, con +27,1 KB en `e61af05` y +25,6 KB en `0190b2b`.
- **Observaciones de la prueba:** sigue el `href` del enlace a la página siguiente, que es el camino sin htmx. El mismo enlace tiene `hx-get` y la interfaz lo usa con htmx; ese camino no lo prueba ningún caso.
- **Qué hacer:** Nada en este caso. El caso nuevo AC3-010 para el camino htmx se propone en AC3-009.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC3-008 · Campos de filtro

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** comprueba los cinco controles por su `<label for>`, con los textos de `docs/uso.md`, y las opciones de cada `<select>`: las dos áreas, las dos decisiones y los dos validadores que resolvieron. Hace 8 consultas, 10 desde `fe9d8f1`, con 436 KB de pico y +9,4 KB en `e61af05`.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC3-009 · Filtros con valores manipulados

- **Salud:** 100. La herramienta lo pone primero en consultas duplicadas, con 5 y puntaje 63, una métrica absoluta fuera de la salud (C-2).
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** cinco `GET` con valores inválidos deben responder sin `5xx` y con el formulario de filtros. E4 muestra que el formulario descarta cada valor inválido con su error y que el rango invertido no aplica «Hasta», como dice `docs/uso.md`. Hace 39 consultas en `b706282` y 49 desde `fe9d8f1`, con 5 repetidas, una por carga (C-2). La memoria pico sube de 1002 a 1040 KB, con +23,5 KB en `e61af05` y C-3 desde `561bba1`. Parsea las cinco respuestas en la Verificación (C-4).
- **Observaciones de la prueba:** no comprueba el aviso del rango invertido que documenta el manual. El criterio no dice qué hacer con un valor inválido, y la Nota del autor lo deja fuera a propósito.
- **Qué hacer:**
  - A.2: caso nuevo AC3-010, «Filtros con htmx» (E4), para el escenario de los filtros y las páginas por htmx, que ningún caso cubre:
    - **Setup** como AC3-004: `#A` aprobada y `#B` rechazada, con la sesión de Valeria.
    - **Ejecución:** «Como Valeria, realizar `GET` a `/validacion/historial/?decision=rechazada` con la cabecera `HX-Request: true`» / «y leer la respuesta.».
    - **Verificación:** «La respuesta retorna código HTTP `200 OK`» / «con la tabla del historial y sin la página entera.» / «La tabla muestra el registro `#B`» / «y no el `#A`.» / «La cabecera `Vary` de la respuesta incluye `HX-Request` y `HX-History-Restore-Request`.».
    - **Nota:** «El formulario de filtros y los enlaces de página usan `hx-get` y reemplazan solo la tabla. `Vary` impide que el navegador muestre la tabla sola al volver atrás (`e6f50ac`).». Marcador `us11`.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado. El hueco de cobertura no cambia el veredicto.

### AC4: Registros de solo lectura

#### Caso AC4-001 · Historial y detalle sin acciones de cambio

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** recorre los formularios de las dos páginas, salvo el de cerrar sesión, los atributos `hx-post`, `hx-put`, `hx-patch` y `hx-delete` de todos los elementos, y los textos de botones y enlaces. E5 lista esos textos y ninguno es de cambio. Hace 14 consultas en dos `GET`, 18 y 2 repetidas desde `fe9d8f1`. La memoria pico es de 453 KB, con +20,6 KB en `e61af05` y +12,1 KB en `0190b2b`.
- **Observaciones de la prueba:** el último oráculo compara por igualdad exacta (`{"Editar", "Eliminar", "Borrar"} & set(acciones)`), así que un botón «Editar resolución» o «Eliminar registro» pasaría. Los otros dos oráculos sí cubren un formulario o un atributo htmx de escritura.
- **Qué hacer:**
  - A.2: en el `.md`, cambiar el último paso de la Verificación por «Ningún botón ni enlace de las dos páginas dice `"Editar"`, `"Eliminar"` ni `"Borrar"`, solo o dentro de un texto más largo.». En el `.py`, cambiar la aserción por `assert not [t for t in acciones if any(p in t for p in ("Editar", "Eliminar", "Borrar"))], f"Acciones ofrecidas: {acciones}"`.
- **¿Se descarta con certeza?:** sí para el resultado de hoy (E5) y para la salud.

#### Caso AC4-002 · Peticiones de escritura al historial y al detalle

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** exige `405` en los cuatro métodos y que la base conserve la decisión, el motivo, el validador y la hora. `require_safe` responde el `405` después de que `user_passes_test` evalúa `puede_validar`. Por eso hace 12 consultas, y 16 sin repetidas desde `fe9d8f1`: una más por petición (C-2). Ocupa 126 KB, porque no dibuja páginas, y no tiene el pico de C-3.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC4-003 · Edición de una solicitud resuelta en la administración

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`. De `124ae67` a `b906a21` falla por su oráculo con «La administración ofrece guardar cambios en una resolución»: la protección de `SolicitudAdmin` llegó con `b706282` (C-1).
- **Veredicto:** Sano.
- **Por qué:** el `GET` en `200` sin «Guardar» es el control de que la página existe. El `POST` debe responder `403` y la base no debe cambiar. `has_change_permission` es falso para una resuelta. Hace 14 consultas en toda la ventana; no pasa por `puede_validar`. La memoria pico es de 1304 KB, con +21,5 KB en `2aa7fc9` (`personas/admin.py`, C-4) y C-3 desde `561bba1`.
- **Observaciones de la prueba:** ninguna. Se solapa con US-07 AC5-004, como dice su Nota.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. Los 20 FAILED anteriores a `b706282` muestran que el oráculo puede fallar.

#### Caso AC4-004 · Borrado de una solicitud resuelta en la administración

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`. De `124ae67` a `b906a21` falla con «Código del borrado: 302», porque el borrado se hacía (C-1).
- **Veredicto:** Sano.
- **Por qué:** el borrado individual debe dar `403`. El de lote no fija código, pero exige que `#A` y `#B` sigan rechazadas en la base. Hace 15 consultas en toda la ventana, 2 de ellas repetidas desde `b706282`, en el límite `DUP_OK` de 2 y fuera de la salud. La memoria pico es de 891 KB, con +20,3 KB en `2aa7fc9` y C-3 en `d7a12ff`.
- **Observaciones de la prueba:** ninguna. El borrado en lote se juzga por la base, que es lo que pide el criterio.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. Los 20 FAILED anteriores a `b706282` muestran que el oráculo puede fallar.

#### Caso AC4-005 · Bloques y acompañantes en la administración

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`. De `124ae67` a `b906a21` falla con «Un bloque de una solicitud resuelta se borró desde /admin/» (C-1).
- **Veredicto:** Defecto real (D-1).
- **Por qué:** sus tres pasos (borrar un `SolicitudBloque`, cambiar y borrar un `Acompanante`) no tienen efecto porque `DeSolicitudResueltaAdmin` los protege. El test es real y sus 20 FAILED anteriores lo muestran. Pero el registro de la resolución también cambia por otra vía que el caso no prueba: E3 edita en `/admin/` el `Bloque` de la agenda que la solicitud usa, y el historial y el detalle muestran el horario nuevo (D-1). Hace 13 consultas sin saltos y la memoria pico es de 589 KB, con C-3 en `d7a12ff` como único movimiento.
- **Observaciones de la prueba:** no cubre un escenario del criterio: «impedir que el registro cambie al editar … sus bloques» incluye las horas del bloque, que el registro lee en vivo.
- **Qué hacer:**
  - A.1 (D-1): Observación QA con los cuatro guiones de D-1, prioridad Media.
  - A.5 (D-1): ADR general nuevo «Qué datos de una solicitud resuelta se congelan», con las opciones de D-1, y la Nota `Depende de ADR-G-NN.` con el número que reciba.
  - A.2 (D-1): agregar al caso, en el `.md` y en el `.py`:
    - **Setup:** «La validadora Valeria Vidal con la sesión iniciada en un segundo cliente HTTP.».
    - **Ejecución, al final:** «Realizar `POST` a `/admin/agenda/bloque/<id>/change/` con el bloque de 09:40 a 11:10 y el horario de 09:45 a 11:05.» (con `dia`, `activo`, `fecha` y `areas` como estaban) / «Como Valeria, realizar `GET` a `/validacion/historial/`» / «y leer el registro `#A`.».
    - **Verificación:** «El registro `#A` muestra los bloques `08:10–09:40`» / «y `09:40–11:10`.».

    El caso falla hasta que se corrija D-1, con las opciones 1 o 2 del ADR.
- **¿Se descarta con certeza?:** sí. E3 reproduce el defecto fuera de pytest y E3b muestra que el panel de la agenda lo evita.

### AC5: Solicitud original desde el registro

#### Caso AC5-001 · Apertura de la solicitud desde su registro

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** sigue el enlace del registro, sin construir la dirección, y compara en el detalle los once datos de la solicitud. La fecha de envío (`01/03/2027 10:00`) es distinta de la de resolución. Hace 14 consultas (historial y detalle), y 18 con 2 repetidas desde `fe9d8f1`. La memoria pico es de 462 KB, con +19,1 KB en `e61af05` y +12,8 KB en `0190b2b`.
- **Observaciones de la prueba:** su Nota deja fuera, como «lectura más exigente», que el detalle cambie al renombrar el área o cambiar la jornada. E3 y E3c muestran que los dos cambian el detalle desde `/admin/`. Lo decide el ADR de D-1. El caso es correcto con el supuesto que declara.
- **Qué hacer:** Nada. Si el ADR de D-1 decide congelar el nombre del área, la corrección se escribe en ese momento.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC5-002 · Enlaces de la aprobada y de la que perdió el bloque

- **Salud:** 100. La herramienta lo pone segundo en consultas duplicadas, con 3 y puntaje 88, fuera de la salud (C-2).
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** el registro de `#B` lleva también «asignada a #A». El caso exige que su enlace abra `#B` y lo distingue por el motivo de cada solicitante. Hace 20 consultas en tres cargas (historial y dos detalles), y 26 con 3 repetidas desde `fe9d8f1`. La memoria pico sube de 512 a 543 KB, con +13,6 KB en `e61af05`.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC5-003 · Detalle sin sesión o sin rol

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`. De `124ae67` a `b906a21` falla con `NoReverseMatch` de `historial_resolucion` (C-1).
- **Veredicto:** Sano.
- **Por qué:** es el control de acceso propio del detalle, con otro solicitante y no con la dueña. Ninguna de las tres respuestas puede ser `200` ni mostrar el motivo de Sofía. Hace 6 consultas, y 8 sin repetidas desde `fe9d8f1`, por las dos cuentas con sesión. Ocupa 81 KB sin el pico de C-3, porque ninguna respuesta dibuja una página.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC5-004 · Número de solicitud inexistente

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** pide un número mayor que el de `#A` y exige `404`, que da `get_object_or_404` sobre `resueltas()`. Hace 4 consultas y 5 desde `fe9d8f1`: el 404 corta antes de `_envoltorio_validacion`, así que no hay par repetido (E1). Ocupa 132 KB, y tiene el pico de C-3 en `d7a12ff` porque la página 404 sí se dibuja.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC5-005 · Datos enviados con código HTML

- **Salud:** 100.
- **Resultado:** pasa en 23 de 66 commits, desde `b706282`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** cubre los dos campos libres del solicitante con dos etiquetas distintas (`<b>` y `<script>`). Exige que ninguna llegue sin escapar y que el texto visible conserve las dos. Hace 6 consultas, una sola carga del detalle, y 8 con 1 repetida desde `fe9d8f1`, con 268 KB de pico.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

---

## 7. Salud global recalculada

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (sin correcciones, qa-2, 2.2) | 29 | 100 |
| Reproducción M1 | 29 | 100,00 (igual) |
| Previsión tras el consumo: este informe no propone `sin_implementacion`, `posible_falso_positivo` ni ajustes | 29 | 100,00 |
| Sin la memoria (C-3 y C-4: las dos métricas de memoria fuera del promedio) | 29 | 100,00 |
| Además sin las consultas de `fe9d8f1` (C-2) | 29 | 100,00 |

C-1, C-5 y C-6 no cambian ninguna salud: C-1 está en filas ERROR y FAILED, que no cuentan. D-1 no rebaja ninguna salud. Con el paso nuevo de A.2, AC4-005 fallará en el ciclo siguiente hasta que se corrija.

Ningún test queda bajo 100 en el último escenario.

| Test | Salud | Causa restante |
| --- | --- | --- |
| Ninguno | — | — |

**Lo que esto dice de la herramienta.**

- B: evidencia para P-1. El pico transitorio de C-3 (+1,83 a +1,84 MB en 25 tests, en `561bba1` y `d7a12ff`) no se reproduce con el mismo código fuera del runner (E7). Falta en los tests cuyas peticiones no dibujan página, y en US-09 cae en otros commits (`0190b2b`, `725d165`). Un test de control vacío por commit, y conservar los registros del runner, lo separarían del código medido.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Destino | Prioridad |
| --- | --- | --- | --- | --- | --- |
| 1 | Observación QA con los cuatro guiones de D-1: el horario de un bloque editado en `/admin/` cambia el registro de las resoluciones (código: `src/agenda/admin.py`, `BloqueAdmin`) | `us-11-historial-de-solicitudes-validador.md`, AC4-005 | D-1 | A.1 | Media |
| 2 | ADR general nuevo «Qué datos de una solicitud resuelta se congelan» (horas del bloque y nombre del área), y Nota `Depende de ADR-G-NN.` en AC4-005 | `docs/adr/adr-general.md`; `us-11-…md`, AC4-005 | D-1 | A.5 | Media |
| 3 | Paso nuevo en AC4-005: editar en `/admin/` el bloque de 09:40 a 11:10 y comprobar que el registro conserva sus horas | `us-11-…md` y `test_historial_de_resoluciones.py`, AC4-005 | D-1 | A.2 | Media |
| 4 | Comprobar en el Setup que el retiro (AC1-002) y la cancelación (AC2-004) ocurrieron | `us-11-…md` y `test_historial_de_resoluciones.py`, AC1-002 y AC2-004 | Observaciones de AC1-002 y AC2-004 (E2) | A.2 | Media |
| 5 | Caso nuevo AC3-010: filtros con htmx (tabla sola y `Vary`) | `us-11-…md` y `test_historial_de_resoluciones.py`, AC3 | Escenario de AC3 sin caso (E4) | A.2 | Media |
| 6 | Buscar «Editar», «Eliminar» y «Borrar» también dentro de textos más largos | `us-11-…md` y `test_historial_de_resoluciones.py`, AC4-001 | Observación de AC4-001 | A.2 | Baja |
| 7 | Reescribir la Nota del autor de AC1-003 con ADR-G-23 | `us-11-…md`, AC1-003 | C-5 | A.2 | Baja |
| 8 | Contexto de ADR-G-19: US-11 ya tiene documento de casos. Es el mismo cambio que la fila 12 del informe de US-07, así que se aplica una vez | `docs/adr/adr-general.md`, ADR-G-19 | C-5 | A.5 | Baja |
| 9 | Evidencia de US-11 para P-1 (pico de C-3, no reproducido en E7) | `../qa-metricas/docs/pendientes-calculo-de-salud.md`, P-1 | C-3 | B | Baja |

---

## 9. Referencias

- Ciclo QA:
  - `docs/tests/qa-1-preparar-la-medicion.md`: 6.3, 7.2, 7.3 y 8.4 a 8.6.
  - `docs/tests/qa-2-medir-y-generar-el-informe.md`: 1, 3, 5.4, 5.5 y 5.6.
  - `docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`: 6 a 14.
  - `docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`: el destino de cada hallazgo.
  - `docs/tests/qa-5-trabajo-entre-ciclos.md`: 1 a 3 y 5.1 a 5.4.
- ADR:
  - ADR-G-13: pruebas de comportamiento en el navegador.
  - ADR-G-18: cambios de la jornada frente a solicitudes ya enviadas.
  - ADR-G-19: qué vista es el registro de las resoluciones.
  - ADR-G-22: una historia, un caso de uso.
  - ADR-G-23: un actor iniciador por caso de uso. Divide US-11 en US-11a y US-11b.
- Informes de este ciclo:
  - `docs/tests/informe_us-07_de79529_conclusiones.md`: R-2 y la fila 12.
  - `docs/tests/informe_us-09_de79529_conclusiones.md`: C-3 y C-4.
- Commits de `main` citados:
  - Sin PR: `e940d8f` (inicio del repositorio).
  - Hasta la llegada de US-11: `53e9928` (#2), `f357707` (#3), `02652a7` (#4), `236d796` (#6, US-04: `BloqueAdmin`), `435667d` (#11), `f6ba198` (#19), `78208b6` (#27, US-09), `124ae67` (#28, US-07), `8d11c4c` (#43, jornada por semana), `da01bef` (#44, US-03), `b906a21` (#47).
  - US-11 y lo que siguió: `b706282` (#48, US-11), `e61af05` (#49), `72ac1e6` (#50, US-20), `2aa7fc9` (#51, US-08), `561bba1` (#53, US-12), `d7a12ff` (#54, US-02), `0190b2b` (#55), `725d165` (#56), `9d2b77c` (#57), `fe9d8f1` (#58, US-08), `e6f50ac` (#62, auditoría de US-11), `d9c19fc` (#66), `de79529` (#70).
  - En la rama `fix/casos-prueba`: `765ae75` (documento de casos y pruebas de US-11).
- Herramienta:
  - `../qa-metricas/src/domain.js`.
  - `../qa-metricas/config.json`.
  - `../qa-metricas/docs/pendientes-calculo-de-salud.md`: P-1 y P-2.
