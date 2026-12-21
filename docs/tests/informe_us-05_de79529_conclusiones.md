# Conclusiones del cruce: informe US-05 (de79529) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-21 |
| Rama | `fix/casos-prueba` (sobre `main` en `de79529`) |
| Informe analizado | `docs/tests/informe_us-05_de79529.md` (26 tests, 66 commits, salud global 93/100, 0 excluidos por etiqueta) |
| Datos crudos | `docs/tests/1-us-05.csv` (7158 filas más el encabezado, 20 columnas) |
| Casos documentados | `docs/tests/us-05-definicion-de-areas-academicas.md` |
| Implementación de las pruebas | `src/personas/tests/test_areas_academicas.py`, con `src/conftest.py` (fixture `fases`) y `src/utiles_pruebas.py` |
| Código revisado (solo lectura) | `src/personas/views.py` (`areas`), `src/personas/permisos.py` (`solo_administradores`), `src/agenda/models.py` (`Bloque.areas_vigentes`, `Bloque.admite`, `Bloque.solo_para`), `src/solicitudes/models.py` (`SolicitudBloque.clean`, `SolicitudBloque.save`), `src/solicitudes/services.py` (`guardar_solicitud_completa`, `motivo_horario_invalido`), `src/solicitudes/wizard.py` (`ajustar_area`), `src/solicitudes/views.py` (`solicitar`), `_tabla_resoluciones.html` y `_tabla_historial.html` |
| Motor de salud revisado | `../qa-metricas`: `src/domain.js` y `config.json`; `docs/pendientes-calculo-de-salud.md` |
| Heredado del ciclo anterior | 2 Observaciones QA (AC1-005 Media, AC6-003 Baja); 3 Notas `Ajuste de salud:` (AC2-002, AC2-003, AC3-005), 0 `Posible falso positivo:`, 5 `Costo explicado:` (AC2-002, AC2-003, AC3-002, AC3-005, AC5-001), 0 `Depende de ADR` |
| Supuestos | (1) Historia US-05, `hash7` = `de79529`, que es a la vez el «Último commit» del informe, el último commit del CSV y `HEAD` de `main`; entre `de79529` y `HEAD` de la rama solo cambian pruebas, `utiles_pruebas.py` y `pytest.ini` (marcadores), así que el código de pruebas medido es el vigente. (2) N se cuenta desde el último commit PASSED en que la métrica estaba dentro de objetivo + tolerancia, como en las conclusiones de US-02 en `de79529`: los saltos anteriores ya los absorbió la mediana. (3) No se proponen ajustes de las métricas de tiempo: una sola máquina y una sola tanda de medición (todas las filas medidas el 2026-12-20) no dan certeza de cuánto es del commit y cuánto del ruido; quedan como Nota. (4) Las reproducciones se hicieron con SQLite (`DB_ENGINE=sqlite3`) en una copia del scratchpad; las cifras de consultas de los 14 tests reproducidos coinciden exactamente con las del CSV (PostgreSQL). (5) Los saltos de `758fc2d` (#69) y `5f55e1f` (#68) se cuentan como ajenos (X): el código que los produce es del asistente de US-02 (R-2 de las conclusiones de US-02), no de US-05 |

Este documento es la única salida del pipeline 3. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta: cada hallazgo lleva su destino y lo aplica el pipeline 4 (`docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`).

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-7)
5. Defectos reales (D-1) y observaciones reales menores (R-1)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-05? Un **falso positivo de salud** es una métrica baja que no se debe a US-05: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Los veredictos y los destinos son los del pipeline 3 del ciclo QA (`docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, sección 10). Cada punto de «Qué hacer» empieza con su destino: A.1 Observación QA, A.2 corrección por código, A.3 `posible_falso_positivo`, A.4 Nota y ajuste de salud, A.5 ADR, A.6 informe rezagado, B pendientes de la herramienta.

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n, con su tipo: FP, X, V, documental u operativo) y cada test las cita. Los defectos reales son D-n y las observaciones reales menores R-n (sección 5).

---

## 2. Resumen

1. **De los 26 tests, 14 están sanos, 10 tienen el resultado real y la salud baja por causas ajenas, y 2 tienen un defecto real.** Sanos: AC1-001 a AC1-004, AC1-006, AC2-001, AC2-004, AC2-005, AC3-001, AC3-003, AC5-002, AC5-003, AC6-001 y AC6-006. Resultado real, salud FP: AC2-003, AC3-002, AC3-004, AC3-005, AC5-001, AC6-002, AC6-003, AC6-004, AC6-005 y AC6-007. Defecto real: AC1-005 (D-1) y AC2-002 (R-1). Ninguno es «Resultado real, costo necesario», «No implementado» ni «Posible FP del resultado».
2. **Hay un defecto real de prioridad Media y una observación real menor, ambos confirmados fuera de pytest.** D-1 (AC1-005, Media): el panel de áreas responde `500` con un identificador de área no numérico (`abc`, vacío o `1.5`), por `get_object_or_404` en `personas/views.py`, línea 150; lo reproduce E1. R-1 (AC2-002, Baja): al enviar la solicitud, las áreas de cada bloque se leen dos veces sin prefetch (`SolicitudBloque.clean` desde `guardar_solicitud_completa` y desde `save`), 2k − 1 lecturas evitables con k bloques; lo reproducen E2 a E4. R-1 es la Observación QA heredada de AC6-003, que estaba en el caso equivocado (C-7).
3. **La mayor causa de la salud baja es el asistente de US-02 medido dentro de los tests de US-05 (C-1), y no hay ninguna regresión de US-05.** `758fc2d` (#69) suma lecturas de `configuracion_parametros` en 10 tests (+20 en AC2-002, +8 en AC6-003) y `5f55e1f` (#68) lecturas de `solicitudes_solicitudbloque` en 6. El único commit de US-05 con saltos es `7770bef` (#65, bloques por área): lecturas de `personas_area` y de 95 a 350 KB de memoria en 5 tests, un costo propio que exige AC6 (C-3), salvo 2 lecturas de AC2-002 (R-1).
4. **La salud global es 93/100 en la herramienta, 93/100 en la reproducción M1 (93,00, igual en los 26 tests) y 94/100 prevista tras el consumo (94,31).** La previsión aplica los ajustes de C-1, C-2 y C-5 en 11 tests. No queda ningún artefacto demostrable más que se pueda quitar: C-4 no baja la salud de este ciclo (las filas ERROR no entran en el cálculo) y el pico de C-6 no cambia ningún puntaje. Como referencia, sin el 0 de AC1-005 (D-1) la previsión sería 98/100.
5. **No hay posibles falsos positivos del resultado.** Tres oráculos son débiles en una parte, pero otra aserción del mismo test cierra el hueco: AC6-003 (el paso 1 manipulado solo afirma `200`), AC6-001 y AC2-004 (el área inactiva solo afirma que hay un aviso o un `200`). Los dos últimos dependen de ADR-05-04 (A.5, ya registrada). Además, AC2-003 deja sin cubrir el retiro de un área ya elegida en el asistente (E7: el código lo maneja bien).
6. **Lo heredado cambia casi entero.** La Observación QA de AC1-005 sigue (D-1, mismas línea y causa). La de AC6-003 se mueve a AC2-002 con cifras nuevas: AC6-003 nunca llega al paso 3 (E6). Las tres Notas `Ajuste de salud:` se vuelven a proponer con N nuevo y con los commits que hoy pesan (`63c714a`, `5f55e1f`, `758fc2d` en vez de `d7a12ff`): AC2-002 `sum_60`, `sum_60` y `memoria_final_mb:sum_40`; AC2-003 `sum_60` ×2; AC3-005 `sum_70` ×2. De las cinco Notas `Costo explicado:`, la cifra de `7770bef` sigue siendo cierta en las cinco, pero la frase «Una parte es evitable» solo es cierta en AC2-002 y se quita en las otras cuatro.
7. **No hay riesgos operativos.** El CSV no tiene filas ajenas a la primera línea de `main` (0 de 7158, script 12.3). La huella de integridad de `docs/tests`, `docs/adr`, `src/conftest.py` y `src/utiles_pruebas.py` (96 archivos) se verificó al cerrar con `sha256sum -c`: todos los archivos están intactos.

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación en Python de `analyze`, `scoreMetric`, `toleranciaRuido`, `minimoEspecialDe`, `limiteCeroDe`, `escalonPersistenteDe` y `aplicarAjusteSaludAPuntaje` con `config.json` (PISO, TOLERANCIA_MIN, ESCALA_RELATIVA, MIN_ESPECIAL_PERSISTENCIA) | Reproduce los 26 puntajes y la global 93,00 exactamente. Sin exclusiones del campo 8 (ningún caso lo tiene). Con ella se calcularon los N (sección 6) y los escenarios (sección 7) |
| M2 | Serie por commit de cada métrica de los 26 tests y commit de cada salto (scripts 12.1 y 12.3); `git show --stat` de cada commit con salto | Saltos de consultas en `2aa7fc9` (#51), `d7a12ff` (#54), `fe9d8f1` (#58), `63c714a` (#60), `7770bef` (#65), `5f55e1f` (#68) y `758fc2d` (#69); clasificados en C-1, C-2, C-3 y R-1. Pico de memoria de +1,8 MB en `561bba1` y `d7a12ff`, revertido en `72ac1e6` (C-6). 0 filas fuera de la primera línea de `main` |
| M3 | Tramos de resultado por commit con su mensaje (script 12.2) | ERROR en los 26 tests de `e940d8f` a `da01bef` (40 commits): `ImportError` de `oev.settings` en los dos primeros y error de colección en los demás (C-4). Desde `29a9106` (#45): 5 tests pasan en los 26 commits; 13 fallan hasta `e61af05` por depender del rol Administrador de US-08 y pasan desde `2aa7fc9` (21 commits); los 7 de AC6 fallan con `AttributeError` (`Bloque` sin `areas`) hasta `eed76db` y pasan desde `7770bef` (6 commits); AC1-005 nunca pasa: desde `2aa7fc9` falla siempre con «El identificador no numérico respondió 500» (D-1) |
| M4 | Ruido de memoria sobre código idéntico: pares de filas de los commits que no tocan código (`b906a21`, `50acfac`, `eed76db`, `d9c19fc`) frente al commit anterior, en los tests que pasan en ambos | 66 pares. Pico: mediana 0,54 KB, p90 1,40 KB, máximo 2,56 KB. Final: mediana 0,61 KB, p90 1,46 KB, máximo 2,76 KB. Ninguno supera el piso de 8 KB: los saltos de memoria mayores que 8 KB son reales |
| M5 | Lectura completa de los 26 casos del `.md`, las 26 funciones del `.py`, `conftest.py`, `utiles_pruebas.py`, el código de `main` que ejercitan y los ADR de la historia y el general | Las fases están bien ubicadas: las lecturas dentro de Ejecución de AC1-004, AC3-005 y AC6-001 hacen falta entre dos acciones y están justificadas en las Notas. Oráculos débiles en una parte en AC2-004, AC6-001 y AC6-003; hueco de cobertura en AC2-003; imports de módulo que rompen la colección en commits viejos (C-4) |
| E1 | Panel de áreas como administrador, fuera de pytest, en `de79529`: `accion=desactivar` con `area` = `abc`, vacío, `1.5`, `999999`, un id válido y sin `area`; `accion=editar` con `area=abc` | `abc`, vacío y `1.5` → `500` (`ValueError: Field 'id' expected a number`); `editar` con `abc` → `500`; `999999` → `404`; sin `area` → `404`; id válido → `302`. Confirma D-1 |
| E2 | Envío del paso 3 del asistente con 1, 2 y 3 bloques, contando consultas por tabla | 43, 57 y 71 consultas; de ellas 7, 9 y 11 de `personas_area` (+2 por bloque). El `GET` del paso 3 hace 17, 18 y 19 consultas, siempre con 2 de `personas_area`: lo que crece por bloque es el envío |
| E3 | Espía sobre `Bloque.areas_vigentes` durante el envío del paso 3 | Por bloque, 2 llamadas sin prefetch: `models.py:390 clean` desde `services.py:298` (`full_clean`) y desde `models.py:428` (`save`). Las 2 llamadas desde `motivo_horario_invalido` (`services.py:555`, desde `views.py:416` y `services.py:267`) sí usan el prefetch |
| E4 | Corrección en memoria: `prefetch_related("areas")` en `bloques_db` de `services.py:292` | 1 bloque: 43 → 42 consultas (7 → 6 de áreas); 3 bloques: 71 → 66 (11 → 6). Las lecturas de áreas quedan constantes. Confirma R-1 y su corrección |
| E5 | AC2-002 en `de79529` con un `fases` falso que cuenta la Ejecución, por tabla | 198 consultas, 185 lecturas (igual que el CSV). Por tabla: `personas_area` 37, `solicitudes_solicitudbloque` 30, `configuracion_parametros` 28, `agenda_bloque` 18, `agenda_bloqueo` 16, `personas_usuario` 15, `personas_sancion` 15, `django_session` 11 (más 9 `UPDATE`), `auth_group` 11, el resto menor |
| E6 | Las funciones de 14 tests llamadas fuera de pytest con un `fases` falso, en `de79529` y en los commits archivados de cada salto (`e61af05`, `2aa7fc9`, `561bba1`, `d7a12ff`, `50acfac`, `63c714a`, `eed76db`, `7770bef`, `0ee34aa`, `5f55e1f`, `758fc2d`, `9d2b77c`, `fe9d8f1`), con la diferencia por tabla de cada salto | Las cifras de Ejecución coinciden con el CSV en los 14 tests y en cada commit. Diferencias: `2aa7fc9` +10 `auth_group` (AC1-006); `d7a12ff` +26 en AC2-002 (`agenda_bloque` 6, `solicitudbloque` 12, `personas_area` 2, `agenda_bloqueo` 6); `63c714a` +2 `personas_usuario`; `7770bef` solo `personas_area` (AC2-002 +14, AC2-003 +3, AC3-002, AC3-005 y AC5-001 +1); `5f55e1f` solo `solicitudbloque`; `758fc2d` `configuracion_parametros` (más 2 de `solicitudbloque` en AC2-002); `fe9d8f1` `auth_group` (AC3-003 +3, AC3-004 +1). Las llamadas sin prefetch a las áreas de un bloque solo ocurren en AC2-002 (4: dos envíos por dos llamadas) |
| E7 | Área retirada a mitad del asistente: el solicitante elige `"Educación Continua"`, el administrador se la quita y el solicitante sigue en los pasos 2 y 3 | Con dos áreas restantes, los pasos 2 y 3 redirigen a `/solicitar/area/?cambiar=1` y no se registra ninguna solicitud. Con una sola restante, los pasos responden `200` con esa área (la fija `ajustar_area`) y no se registra nada con la retirada. Sin defecto: hueco de cobertura de AC2-003 |
| E8 | Paso 1 de AC6-003 con el bloque exclusivo ajeno (envío manipulado) | `200`, título «Paso 1: Selecciona fecha y horario», sin avisos, con el error de formulario «Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros.» |
| E9 | Área inactiva en el editor de bloques (AC6-001) y en la cuenta nueva (AC2-004) | Bloque: aviso «Escoja una opción válida. <pk> no es una de las opciones disponibles.» y la restricción no cambia. Cuenta: `200` con «Escoja una opción válida», sin el mensaje de AC2-004, y la cuenta no se crea. Es el mensaje genérico de ADR-05-04 |
| E10 | Colección en commits viejos con los imports de `CambioArea` y `Bloqueo` quitados del módulo (solo en la copia) | En `da01bef`: AC1-006, AC2-002, AC3-001 y AC3-002 pasan, AC3-004 falla. En `8d11c4c`, `2865189` y `78208b6`: los cuatro pasan. En `f6ba198`: pasan AC1-006, AC3-001 y AC3-002; AC2-002 falla («El paso 3 del recorrido 1 no avanzó»). Confirma C-4 |
| E11 | Memoria de AC2-001 en `2aa7fc9`, `561bba1`, `d7a12ff` y `72ac1e6`, un test por proceso, con el precalentamiento del `conftest.py` y `tracemalloc` | Pico de 703 a 708 KB y final de 477 a 482 KB en los cuatro, con los mismos archivos en la cima. El pico de 2,6 MB del CSV en `561bba1` y `d7a12ff` no se reproduce (C-6) |
| P1 | La suite de US-05 en la copia, 3 veces, por turnos, con `DB_ENGINE=sqlite3` | Las 3 veces: 25 passed, 1 failed (AC1-005, `ValueError: Field 'id' expected a number but got 'abc'`), de 15 a 17 s. Coincide con la última columna del informe |

**Límites del método.**

- Las reproducciones usan SQLite y la herramienta PostgreSQL. Las consultas coinciden exactamente en los 14 tests reproducidos (E5, E6), pero los tiempos y la memoria no se comparan entre motores.
- E11 no reproduce el pico de C-6, así que su causa queda sin identificar: puede ser del runner (orden de tests, fork, lo que el precalentamiento no cubre) en esas dos corridas. Por eso C-6 va a B y no a A.4.
- M4 compara commits distintos con el mismo código, medidos en la misma tanda; no dice si el mismo commit, corrido dos veces, da la misma memoria (P-2 de la herramienta).
- E10 solo prueba la colección y el resultado en 5 commits archivados; el efecto de C-4 sobre la salud no se puede calcular sin volver a medir, porque la serie de los tests que pasarían antes de `29a9106` sería más larga y su mediana otra.
- La memoria propia de `7770bef` (C-3) no se descompuso por objeto: se clasifica como V porque el único código nuevo que corre en esos tests es el de AC6, no porque se haya probado que cada KB es necesario.

---

## 4. Causas transversales

### C-1. El asistente de US-02 medido dentro de los tests de US-05 (X)

**Qué pasa.** Los tests que recorren el asistente de solicitud de US-02 miden en Ejecución el código de US-02, porque el criterio de US-05 es lo que el asistente ofrece o acepta con cada área. Dos commits de otras historias suben esas consultas después del último commit en que estaban dentro del objetivo: `5f55e1f` (#68, defectos QA de la solicitud de US-02) agrega lecturas de `solicitudes_solicitudbloque`, y `758fc2d` (#69, marcas de tope de US-04) agrega lecturas repetidas de `configuracion_parametros` dentro del asistente (R-2 de las conclusiones de US-02). En AC2-002 pesa además `63c714a` (#60, auditoría de US-10): +2 de `personas_usuario`. El salto de `d7a12ff` (#54, US-02) que citaban las Notas heredadas ya lo absorbió la mediana.

**Tests afectados.** AC2-002, AC2-003, AC3-002, AC3-005, AC5-001, AC6-002, AC6-003, AC6-004, AC6-005 y AC6-007.

**Evidencia.** E6, por tabla: `5f55e1f` +2 en AC2-002, AC6-002 y AC6-003, +1 en AC2-003, AC3-005 y AC5-001; `758fc2d` +20 en AC2-002 (18 de `configuracion_parametros` y 2 de `solicitudbloque`), +8 en AC6-003, +4 en AC2-003, +3 en AC6-002 y AC6-007, +2 en AC6-004 y AC6-005, +1 en AC3-002, AC3-005 y AC5-001. En memoria, `758fc2d` suma +31,1 KB de pico y +28,9 KB final en AC2-002, y +13,8 KB y +12,8 KB en AC6-003. Ninguno de los dos commits toca `personas/` ni el código de áreas de `agenda/`.

**Cómo comprobarlo.** Script 12.1 sobre cada test y `git show --stat 5f55e1f 758fc2d`; E6 da la tabla de cada consulta nueva.

**Destino.** A.4 en cada test afectado, con el N de la sección 6 (de 50 a 90), y la indicación de quitar el ajuste cuando la métrica dé 100 sin él. No es A.2: el asistente es la acción bajo prueba y no se puede mover a Setup. La repetición de `configuracion_parametros` ya es R-2 de US-02, así que no se repite aquí como hallazgo.

### C-2. Las lecturas del rol de US-08 en el panel (X)

**Qué pasa.** Los paneles del administrador leen los grupos del usuario para decidir el acceso. `2aa7fc9` (#51, US-08) cambió la puerta del panel de `staff_member_required` a `solo_administradores`, que lee los grupos. `fe9d8f1` (#58, primer administrador de US-08) hizo que `Usuario.es_administrador` y `_puede_pasar` ya no se resuelvan con `is_staff` y lean siempre el rol: un superusuario como el de AC3-004 suma una lectura de `auth_group`.

**Tests afectados.** AC1-006 (+10 en `2aa7fc9`), AC3-003 (+3 en `fe9d8f1`) y AC3-004 (+1 en `fe9d8f1`).

**Evidencia.** E6: los tres saltos son solo `SELECT auth_group`. En AC1-006 y AC3-003 la mediana ya los absorbió (100). En AC3-004 no: 13 commits PASSED con 8 consultas (`29a9106` a `9d2b77c`) y 13 con 9 (`fe9d8f1` a `de79529`) dan una mediana de 8,5 y un puntaje de 88 en `consultas_db` y `consultas_lectura`.

**Cómo comprobarlo.** Script 12.1 sobre AC3-004 y `git diff fe9d8f1^1 fe9d8f1 -- src/personas/models.py src/personas/views.py`: cambia `es_administrador`, `destino_tras_login` y `_puede_pasar`, no `areas()`.

**Destino.** A.4 en AC3-004: `consultas_db:sum_90` y `consultas_lectura:sum_90`, con la indicación de quitarlos cuando la mediana llegue a 9 (con un commit más en 9 basta, C-5). En AC1-006 y AC3-003, nada.

### C-3. El costo propio de los bloques por área de `7770bef` (V)

**Qué pasa.** `7770bef` (#65) implementó AC6 de esta historia: los bloques reservados para algunas áreas. Desde entonces, el asistente lee las áreas de los bloques que muestra (con prefetch) y valida el área de cada bloque al guardar. Es un costo que exige AC6 y no lleva ajuste (10.3), salvo la parte evitable de AC2-002 (R-1).

**Tests afectados.** AC2-002 (+14 lecturas de `personas_area`, de ellas 2 evitables; +347,8 KB de pico, +36,3 KB final, +21 ms), AC2-003 (+3; +158,3 KB de pico), AC3-002 (+1; +95,7 KB de pico, +24,7 KB final), AC3-005 (+1; +99,6 KB, +24,7 KB) y AC5-001 (+1; +98,4 KB, +23,6 KB).

**Evidencia.** E6: el salto de `7770bef` es solo de `personas_area` en los cinco tests. E3: fuera de AC2-002 todas las lecturas de áreas usan el prefetch. M4: la memoria sube muy por encima del ruido (máximo 2,76 KB).

**Cómo comprobarlo.** Script 12.1 y `git diff --stat 7770bef^1 7770bef -- src`: toca `agenda/` (modelo, migración `0006_bloque_areas`, formulario, servicios, vistas y `_calendario.html`) y `solicitudes/` (`calendar.py`, `forms.py`, `models.py`, `services.py`, `views.py` y `bloques_dia.html`).

**Destino.** A.4, solo Nota `Costo explicado:` en los cinco casos. Las Notas heredadas siguen siendo ciertas en su cifra, pero en AC2-003, AC3-002, AC3-005 y AC5-001 se quita «Una parte es evitable…»: en esos tests no hay ninguna lectura sin prefetch (E6). En AC2-002 la frase se mantiene y cita R-1 en su caso nuevo (C-7).

### C-4. Imports de módulo que rompen la colección antes de `29a9106` (FP)

**Qué pasa.** El `.py` importa al inicio `CambioArea` (que existe desde `29a9106`, #45) y `Bloqueo` (desde `dc057b4`, #23). En los 40 commits anteriores a `29a9106`, la colección falla y los 26 tests quedan en ERROR, aunque algunos podrían correr: el código que prueban ya existía. Es un anacronismo evitable. El de AC6 (`Bloque` sin `areas` hasta `7770bef`) y la dependencia del rol Administrador de US-08 (FAILED de `29a9106` a `e61af05`, con avisos vacíos y `NoReverseMatch` de `panel_usuario`, `panel_usuario_nuevo` o `panel_usuarios_cargar`) son inevitables.

**Tests afectados.** Todos en el resultado; con historia ganable, AC1-006, AC2-002, AC3-001 y AC3-002.

**Evidencia.** M3 y E10: sin esos dos imports de módulo, AC1-006, AC2-002, AC3-001 y AC3-002 pasan en `da01bef`, `8d11c4c`, `2865189` y `78208b6`; AC2-002 falla en `f6ba198`; AC3-004 falla en `da01bef`. No cambia la salud de este ciclo: la herramienta no usa las filas ERROR.

**Cómo comprobarlo.** Script 12.2 sobre cualquier test (ERROR de colección hasta `da01bef`) y `git show da01bef:src/personas/models.py | grep -c CambioArea` (0).

**Destino.** A.2 en el `.py` (`utiles_pruebas.py` ya importa los modelos dentro de las funciones por la misma razón, qa-1, 8.5): quitar `CambioArea` del import de módulo e importarlo dentro de `test_ac1_005_accion_repetida_o_desconocida` (`from personas.models import CambioArea`), y quitar `Bloqueo` e importarlo dentro de `test_ac6_007_restriccion_en_todas_las_semanas` (`from agenda.models import Bloqueo`). El `.md` no cambia: los guiones no nombran los imports. Se mide en el ciclo siguiente.

### C-5. Escalones recientes que la mediana todavía no absorbe (FP)

**Qué pasa.** Los tests de AC6 pasan solo en 6 commits (`7770bef` a `de79529`) y los saltos ajenos de C-1 caen en los dos últimos commits con código (`5f55e1f` y `758fc2d`). Con 6 valores, la mediana sigue en el nivel anterior y el último commit queda por encima. En AC3-004 pasa lo mismo con 13 commits contra 13 (C-2). Es un escalón persistente: la salud se recupera sola con los commits siguientes. AC6-001 y AC6-006 están en 100 con la misma ventana corta, sin saltos.

**Tests afectados.** AC3-004, AC6-002, AC6-003, AC6-004, AC6-005 y AC6-007.

**Evidencia.** Series (M2): AC6-002 43 → 48, AC6-003 75 → 85, AC6-004 40 → 42, AC6-005 21 → 23, AC6-007 73 → 76, todo de `5f55e1f` y `758fc2d` (E6); AC3-004 8 → 9 en `fe9d8f1`.

**Cómo comprobarlo.** Script 12.1: los últimos dos o tres commits están sobre la mediana y ninguno de los commits de US-05 aparece entre los saltos.

**Destino.** A.4 con la indicación de quitar el ajuste cuando la métrica dé 100 sin él. Sin A.3: el veredicto no cambia y el commit de cada salto se conoce.

### C-6. Pico de memoria de +1,8 MB en `561bba1` y `d7a12ff` (FP)

**Qué pasa.** En AC2-001, AC2-002, AC2-003 y AC3-002, la memoria de pico y la final suben unos 1879 KB en `561bba1` (#53, US-12) y siguen así en `d7a12ff` (#54); `72ac1e6` (#50) las devuelve al nivel anterior. Ningún puntaje cambia, porque la mediana lo ignora. Pero `escalonPersistenteDe` lo elige como escalón persistente de la memoria de AC2-002 y AC2-003: después de la bajada, las subidas reales de `d7a12ff` (+45 KB) y `7770bef` (+348 KB) dejan el mínimo posterior por encima de antes + tolerancia, y la función informa el tamaño del pico (1835 KB) en vez de lo que persistió.

**Tests afectados.** AC2-001, AC2-002, AC2-003 y AC3-002 (pico); AC2-002 y AC2-003 (escalón mal elegido).

**Evidencia.** M2 y E11: el pico no se reproduce fuera del runner (703 a 708 KB en los cuatro commits). `561bba1` no agrega dependencias ni imports diferidos; `72ac1e6` agrega `reportlab` y lo importa en `uso/checkout/pdf.py`, lo que no explica una bajada. El mismo pico aparece en las conclusiones de US-01 (C-3), US-04 (C-7) y US-07 (C-5).

**Cómo comprobarlo.** Script 12.1 sobre AC2-001 (memoria de `2aa7fc9` a `72ac1e6`).

**Destino.** B: evidencia para P-1 (un salto que sube y baja a la vez en muchos tests y no se reproduce en un test aislado), y una mejora de `escalonPersistenteDe`: medir el escalón como lo que persiste (mínimo posterior menos el valor anterior), no como el salto del commit. Con esa regla, el escalón de AC2-002 y AC2-003 sería el de `7770bef`.

### C-7. Notas y Observación QA heredadas desactualizadas (documental)

**Qué pasa.** Cuatro cosas heredadas no coinciden con la medición nueva o con `main`:

1. La Observación QA de AC6-003 (Baja) describe un costo que AC6-003 no mide: el test nunca llega al paso 3 (el envío manipulado se queda en el paso 1 y el segundo recorrido vuelve al paso 1 desde el paso 2). Las lecturas sin prefetch solo ocurren en AC2-002 (E6). Además, sus cifras («de 61 a 69 consultas con 3 bloques») y su línea (386) ya no son las de `main`: hoy son 71 consultas con 3 bloques, 11 de áreas (E2), y la llamada está en la línea 390.
2. Las Notas `Costo explicado:` de AC2-003, AC3-002, AC3-005 y AC5-001 dicen «Una parte es evitable: la lectura de las áreas de cada bloque sin prefetch». En esos tests no hay ninguna lectura sin prefetch (E3, E6).
3. Las tres Notas `Ajuste de salud:` atribuyen la subida a `d7a12ff`, que la mediana ya absorbió; hoy la parte ajena es de `63c714a`, `5f55e1f` y `758fc2d`, con N distintos.
4. La Observación QA de AC1-005 cita `main` en `d9c19fc`; el defecto sigue igual en `de79529`.

**Tests afectados.** AC1-005, AC2-002, AC2-003, AC3-002, AC3-005, AC5-001 y AC6-003.

**Evidencia.** E2, E3, E6 y las series de M2.

**Cómo comprobarlo.** Comparar las Notas con la sección 6 de este informe y `sed -n 386,392p src/solicitudes/models.py`.

**Destino.** A.1 en AC6-003 (quitar Etiqueta y Observación QA) y en AC2-002 (agregar R-1 con las cifras nuevas); A.1 en AC1-005 (actualizar el commit de referencia a `de79529`); A.4 en las Notas de ajuste (reescribirlas con el N nuevo) y en las de costo (quitar la frase de la parte evitable en los cuatro casos).

---

## 5. Defectos reales y observaciones reales menores

### D-1. El panel de áreas responde 500 con un identificador no numérico (Media). Caso AC1-005

**Qué pasa.** Desde `29a9106` (#45), cuando se introdujo el panel de áreas, `accion=desactivar`, `reactivar` o `editar` con `area=abc`, `area=` o `area=1.5` responde `500`; con `area=999999` responde `404`. El test falla con «El identificador no numérico respondió 500» en los 21 commits desde `2aa7fc9` hasta `de79529` (antes fallaba en los avisos por la puerta de US-08, C-4).

**Causa.** `areas()` en `src/personas/views.py`, línea 150 (`c399724`, dentro de `29a9106`): `get_object_or_404(Area, pk=request.POST.get("area"))`. Con un valor no numérico, Django lanza `ValueError` al convertir la clave, antes de buscar, y `get_object_or_404` solo atrapa `DoesNotExist`.

**Reproducción.** E1 (fuera de pytest) y P1 (las 3 corridas, `ValueError: Field 'id' expected a number but got 'abc'`).

**Corrección.** Validar que `request.POST.get("area")` sea un entero positivo antes de buscar (o atrapar `ValueError` y `TypeError`) y responder `404`, como con un identificador inexistente.

**Impacto.** Es una entrada manipulada, sin efectos en los datos, pero queda en los registros como error del servidor y no como un rechazo controlado.

**Destino.** A.1 (Media): la Observación QA heredada sigue; solo cambia el commit de referencia (`de79529`).

### R-1. Las áreas de cada bloque se leen sin prefetch al guardar la solicitud (Baja). Caso AC2-002

**Qué pasa.** Desde `7770bef` (#65), al enviar la solicitud del asistente, cada bloque lee sus áreas dos veces sin prefetch. Con k bloques suma 2k lecturas de `personas_area`, de las que 2k − 1 son evitables: con 1, 2 y 3 bloques, el envío del paso 3 hace 43, 57 y 71 consultas, 7, 9 y 11 de ellas de áreas. En AC2-002 son 2 de las 14 lecturas que sumó `7770bef` (dos envíos de un bloque).

**Causa.** `guardar_solicitud_completa` (`src/solicitudes/services.py`, línea 292) carga `bloques_db = Bloque.objects.filter(id__in=bloques_ids)` sin `prefetch_related("areas")`. Después, `SolicitudBloque.clean` (`src/solicitudes/models.py`, línea 390) llama a `self.bloque.admite(...)`, que recorre `areas_vigentes` (`src/agenda/models.py`, línea 86), dos veces por bloque: desde `full_clean` (`services.py`, línea 298) y desde `save` (`models.py`, línea 428), que vuelve a llamar a `clean`.

**Reproducción.** E2 (consultas por número de bloques), E3 (origen de cada llamada) y E4 (con el prefetch, 43 → 42 con 1 bloque y 71 → 66 con 3; las lecturas de áreas quedan en 6).

**Corrección.** `Bloque.objects.filter(id__in=bloques_ids).prefetch_related("areas")` en `services.py`, línea 292.

**Impacto.** Las consultas del envío dejan de crecer con el número de bloques. No cambia qué bloques se aceptan.

**Destino.** A.1 (Baja): la Observación QA heredada de AC6-003 pasa a AC2-002 con estas cifras (C-7).

---

## 6. Análisis test por test

### AC1: Edición y desactivación de áreas académicas

#### Caso AC1-001 · Creación de un área

- **Salud:** 100.
- **Resultado:** PASSED en 21 commits, desde `2aa7fc9` (#51) hasta `de79529`. FAILED de `29a9106` a `e61af05` (5 commits) porque el panel pedía `is_staff` y el administrador del test no lo es (puerta de US-08, inevitable); ERROR de colección antes (C-4).
- **Veredicto:** Sano.
- **Por qué:** 12 consultas en los 21 commits, sin ningún salto; memoria de pico entre 413 y 415 KB, bajo el ruido de M4; tiempo de 26 ms estable.
- **Observaciones de la prueba:** El oráculo toma la clave primaria como el identificador del criterio; si se decide una sigla visible, el caso cambia (ADR-05-02, pendiente).
- **Qué hacer:** Nada propio. C-4 (A.2) se aplica al archivo desde la sección 4; ADR-05-02 ya está registrada.
- **¿Se descarta con certeza?:** Sí: serie plana y resultado estable desde que existe la puerta de US-08.

#### Caso AC1-002 · Edición del nombre de un área

- **Salud:** 100.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`; FAILED de `29a9106` a `e61af05` (puerta de US-08).
- **Veredicto:** Sano.
- **Por qué:** 24 consultas constantes desde `2aa7fc9`, aunque el test lee además el historial del solicitante (US-09), que no cambió en ese tramo; memoria final de 307 a 308 KB.
- **Observaciones de la prueba:** El oráculo «`"Educación Continua"` in historial» es suficiente: en `_tabla_historial.html` (línea 55) el nombre del área solo aparece en las filas, no en un filtro o encabezado fijo.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC1-003 · Nombre vacío o duplicado

- **Salud:** 100.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`; FAILED de `29a9106` a `e61af05` (puerta de US-08).
- **Veredicto:** Sano.
- **Por qué:** 35 consultas para cuatro envíos rechazados, sin variación; memoria de pico de 754 a 761 KB.
- **Observaciones de la prueba:** No cubre nombres que difieren solo en tildes o espacios, que el panel acepta como distintos y la carga por planilla confunde; está registrado como ADR-05-03 (pendiente), con el defecto descrito ahí.
- **Qué hacer:** Nada propio: ADR-05-03 (A.5) ya está registrada y el caso depende de su decisión.
- **¿Se descarta con certeza?:** Sí, para lo que prueba hoy.

#### Caso AC1-004 · Desactivación y reactivación

- **Salud:** 100.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`; FAILED de `29a9106` a `e61af05` (puerta de US-08).
- **Veredicto:** Sano.
- **Por qué:** 23 consultas constantes; el `refresh_from_db` y la lectura de la fila entre la desactivación y la reactivación están en Ejecución porque hacen falta antes de reactivar, y suman siempre lo mismo.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC1-005 · Acción repetida, desconocida o sobre un área inexistente

- **Salud:** 0 (las 10 métricas en 0: no tiene ningún commit PASSED).
- **Resultado:** Nunca pasa. FAILED de `29a9106` a `e61af05` en los avisos (puerta de US-08); desde `2aa7fc9` hasta `de79529` (21 commits) falla siempre con «AssertionError: El identificador no numérico respondió 500».
- **Veredicto:** Defecto real.
- **Por qué:** La misma aserción del oráculo falla en los 21 commits desde que el test puede llegar a ella, y E1 reproduce el `500` fuera de pytest en `de79529` con `abc`, vacío y `1.5`. No es `sin_implementacion`: el test no está en `skip` y la funcionalidad existe. La Ejecución mide 30 consultas y 28 lecturas (E6), que no cuentan para la salud porque el test nunca pasa.
- **Observaciones de la prueba:** El oráculo acepta `400` o `404` para el identificador no numérico; es correcto, porque el criterio pide rechazarlo «sin efectos» y no fija el código. `client.raise_request_exception = False` está bien acotado a esa sola petición.
- **Qué hacer:**
  - A.1 (D-1): la Observación QA heredada sigue (Media); actualizar «Defecto real en `main` (`d9c19fc`)» a `de79529`.
- **¿Se descarta con certeza?:** Sí: el defecto está en el código de `main` (`personas/views.py`, línea 150) y se reproduce fuera de pytest.

#### Caso AC1-006 · Gestión restringida al administrador

- **Salud:** 100.
- **Resultado:** PASSED en los 26 commits desde `29a9106` (#45).
- **Veredicto:** Sano.
- **Por qué:** `2aa7fc9` (#51) sumó 10 lecturas de `auth_group` (20 → 30, E6) al cambiar la puerta a `solo_administradores` de US-08 (C-2); la mediana de 30 ya lo absorbió. La memoria sube 4 a 8 KB en `b706282`, `2aa7fc9` y `72ac1e6`, cada vez bajo el piso.
- **Observaciones de la prueba:** No prueba la cuenta de soporte (`is_staff` sin el rol de administrador); está en ADR-05-06 (pendiente). Es uno de los cuatro tests que ganarían historia con C-4 (E10: pasa en los cinco commits archivados, de `f6ba198` a `da01bef`).
- **Qué hacer:** Nada propio: C-4 (A.2) desde la sección 4 y ADR-05-06 (A.5) ya registrada.
- **¿Se descarta con certeza?:** Sí.

### AC2: Pertenencia de un usuario a varias áreas

#### Caso AC2-001 · Asociación a varias áreas

- **Salud:** 100.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`; FAILED de `29a9106` a `e61af05` con `NoReverseMatch` de `panel_usuario_nuevo` (la cuenta nueva es de US-08, inevitable).
- **Veredicto:** Sano.
- **Por qué:** 27 consultas constantes. La memoria tiene el pico de +1878 KB de `561bba1` y `d7a12ff`, revertido en `72ac1e6` (C-6); sin él, el pico se queda en 706 KB.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada propio. El pico es evidencia de C-6 (B), en la sección 4.
- **¿Se descarta con certeza?:** Sí para el puntaje; el pico de memoria no se reproduce (E11).

#### Caso AC2-002 · Áreas disponibles al solicitar

- **Salud:** 75 (`consultas_db` 53, `consultas_lectura` 48, `memoria_peak_mb` 0, `memoria_final_mb` 60, `duracion_ejecucion` 85). Con los ajustes propuestos, 82 (81, 79, 0, 76, 85).
- **Resultado:** PASSED en los 26 commits desde `29a9106` (#45).
- **Veredicto:** Defecto real (R-1).
- **Por qué:** Desde el último commit dentro del objetivo (`50acfac`, 160 consultas y 147 lecturas) suben 38 hasta 198 y 185: `63c714a` +2 (`personas_usuario`, US-10), `7770bef` +14 (`personas_area`, propio), `5f55e1f` +2 y `758fc2d` +20 (US-02, C-1). Ajenos, 24 de 38: 63 %, N = 60. De las 14 propias, 12 son V (C-3) y 2 son R-1: los dos envíos leen dos veces las áreas de su bloque sin prefetch (E3, E6). Memoria de pico: de 1192 a 1574 KB, +347,8 KB de `7770bef` (propio) y +31,1 KB de `758fc2d`: 8 %, sin ajuste. Memoria final: de 594 a 660 KB, +36,3 KB de `7770bef` y +28,9 KB de `758fc2d`: 44 %, N = 40. Tiempo: +21 ms de `7770bef` y +19 ms de `758fc2d` (supuesto 3, sin ajuste).
- **Observaciones de la prueba:** El criterio exige recorrer dos veces el asistente de US-02, así que casi todo lo medido es de esa historia (Nota heredada, sigue cierta). El oráculo pide `302` en los 8 pasos y que cada solicitud quede con su área: prueba el criterio.
- **Qué hacer:**
  - A.1 (R-1): agregar Etiqueta QA (Baja) y la Observación QA de R-1 (sección 5), que viene de AC6-003 con las cifras nuevas.
  - A.4: reescribir la Nota `Ajuste de salud:` con `consultas_db:sum_60`, `consultas_lectura:sum_60` y `memoria_final_mb:sum_40`, porque `63c714a` (+2), `5f55e1f` (+2) y `758fc2d` (+20) traen 24 de las 38 consultas que subió desde `50acfac`, y `758fc2d` 28,9 de los 66,4 KB de memoria final que subió desde `eed76db`. Quitar la mención de `d7a12ff`. Quitar los ajustes cuando la métrica dé 100 sin ellos.
  - A.4: la Nota `Costo explicado:` (+14 en `7770bef`) sigue cierta; la parte evitable ahora cita R-1 en este mismo caso, y se agrega el costo propio en memoria (+347,8 KB de pico, +36,3 KB final) y en tiempo (+21 ms), sin ajuste.
- **¿Se descarta con certeza?:** Sí para las consultas (E5 y E6 dan la tabla de cada una). La memoria de `7770bef` se clasifica como V sin descomponerla (límites del método).

#### Caso AC2-003 · Retiro de una de sus áreas

- **Salud:** 86 (`consultas_db` 76, `consultas_lectura` 74, `memoria_peak_mb` 17, `memoria_final_mb` 91). Con los ajustes propuestos, 89.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`; FAILED de `29a9106` a `e61af05` con `NoReverseMatch` de `panel_usuario` (US-08, inevitable).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Desde `eed76db` (66 consultas, 61 lecturas) suben 8: `7770bef` +3 (`personas_area`, propio, con prefetch), `5f55e1f` +1 y `758fc2d` +4 (C-1). Ajenos, 5 de 8: 62 %, N = 60. Memoria de pico: +158,3 KB de `7770bef` (propio) y +21,2 KB de `5f55e1f`: 11 %, sin ajuste. Memoria final: 91, porque desde `0ee34aa` sube 13 KB en dos pasos bajo el piso (`5f55e1f` +5,5 KB y `758fc2d` +6,6 KB, después de +7,9 KB de `7770bef`); ninguno supera la tolerancia, así que no hay salto que repartir.
- **Observaciones de la prueba:** El caso no cubre que el solicitante ya hubiera elegido el área retirada en el asistente: hoy entra al asistente después del retiro y con una sola área restante, así que `ajustar_area` la fija sola. E7 confirma que el código maneja también el caso con el área ya elegida y dos restantes (redirige a `/solicitar/area/?cambiar=1`), pero ningún caso lo prueba (falso negativo). El panel de cuentas de US-08 está en Ejecución porque el retiro es la acción bajo prueba.
- **Qué hacer:**
  - A.4: reescribir la Nota `Ajuste de salud:` con `consultas_db:sum_60` y `consultas_lectura:sum_60`, porque `5f55e1f` (+1) y `758fc2d` (+4) traen 5 de las 8 consultas que subió desde `eed76db`; quitar la mención de `d7a12ff`. Quitar los ajustes cuando la métrica dé 100 sin ellos.
  - A.4: en la Nota `Costo explicado:` (+3 en `7770bef`), quitar «Una parte es evitable…» (aquí todas las lecturas usan el prefetch, E6) y agregar el pico de memoria propio (+158,3 KB).
  - A.2: ampliar el caso con un tercer área. Setup: el solicitante tiene `"Decanatura"`, `"Educación Continua"` y `"Rectoría"`, con sesión iniciada, y ya eligió `"Educación Continua"` en el asistente y envió el paso 1. Ejecución: el administrador le quita `"Educación Continua"`; el solicitante envía el paso 2. Verificación: el paso 2 redirige con `302` a `/solicitar/area/?cambiar=1` y no se registra ninguna solicitud con `"Educación Continua"`. El mismo texto en el `.md` y en el `.py`.
- **¿Se descarta con certeza?:** Sí para las consultas (E6); la memoria final no tiene un salto que repartir.

#### Caso AC2-004 · Solicitante sin área activa

- **Salud:** 100.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`; FAILED de `29a9106` a `e61af05` (`NoReverseMatch` de US-08).
- **Veredicto:** Sano.
- **Por qué:** 31 consultas constantes para tres envíos rechazados; memoria de pico de 533 a 536 KB.
- **Observaciones de la prueba:** Con el área inactiva, el oráculo solo afirma `200` y que la cuenta no se crea, sin el motivo que pide el criterio («informando el motivo»). E9: la página muestra el mensaje genérico «Escoja una opción válida», no el de AC2-004. El hueco está decidido a esperar ADR-05-04 (mensaje ante un área inactiva), que lista este caso.
- **Qué hacer:** Nada propio: ADR-05-04 (A.5) ya está registrada; cuando se decida, el caso afirma el literal elegido.
- **¿Se descarta con certeza?:** Sí: lo que el criterio pide guardar o no guardar está afirmado; el mensaje depende de una decisión.

#### Caso AC2-005 · Conteo de personas por área

- **Salud:** 100.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`; FAILED de `29a9106` a `e61af05` (puerta de US-08).
- **Veredicto:** Sano.
- **Por qué:** 5 consultas para el listado completo, iguales en los 21 commits, aunque haya dos áreas y tres usuarios: el conteo no crece con las filas.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

### AC3: Desactivación sin pérdida de historial

#### Caso AC3-001 · Área desactivada fuera del formulario

- **Salud:** 100.
- **Resultado:** PASSED en los 26 commits desde `29a9106`.
- **Veredicto:** Sano.
- **Por qué:** 16 consultas constantes. La memoria de pico subió +18,9 KB en `e61af05` (#49, identidad visual, X) y +7,4 KB en `0190b2b` (#55); la mediana ya lo absorbió.
- **Observaciones de la prueba:** Ganaría historia con C-4 (E10: pasa en los cinco commits archivados, de `f6ba198` a `da01bef`).
- **Qué hacer:** Nada propio: C-4 (A.2) desde la sección 4.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-002 · Envío con un área desactivada

- **Salud:** 91 (`consultas_db` 89, `consultas_lectura` 88, `memoria_peak_mb` 54, `memoria_final_mb` 83). Con los ajustes propuestos, 93.
- **Resultado:** PASSED en los 26 commits desde `29a9106`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Desde `eed76db` (36 consultas, 33 lecturas) suben 2: `7770bef` +1 (`personas_area`, propio) y `758fc2d` +1 (`configuracion_parametros`, C-1). Ajeno, 1 de 2: 50 %, N = 50. La memoria sube solo en `7770bef` (+95,7 KB de pico, +24,7 KB final): costo propio (C-3), sin ajuste. Tiene el pico de C-6 en `561bba1` y `d7a12ff`, sin efecto en el puntaje.
- **Observaciones de la prueba:** El área manipulada solo afirma `200` sin avanzar, sin el mensaje: depende de ADR-05-04, que lista este caso. Gana historia con C-4 (E10).
- **Qué hacer:**
  - A.4: `consultas_db:sum_50` y `consultas_lectura:sum_50`, porque `758fc2d` trae 1 de las 2 consultas que subió desde `eed76db`. Quitarlos cuando la métrica dé 100 sin ellos. Es una Nota nueva: el caso no tenía ajuste heredado.
  - A.4: en la Nota `Costo explicado:` (+1 en `7770bef`), quitar «Una parte es evitable…» y agregar la memoria propia (+95,7 KB de pico, +24,7 KB final).
- **¿Se descarta con certeza?:** Sí: E6 da la tabla de cada consulta nueva.

#### Caso AC3-003 · Conservación del historial

- **Salud:** 100.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. FAILED de `29a9106` a `b906a21` con `NoReverseMatch` de `historial_validacion` (US-11, que llega en `b706282`) y de `b706282` a `e61af05` en el aviso de la desactivación (puerta de US-08); ambos inevitables.
- **Veredicto:** Sano.
- **Por qué:** `fe9d8f1` (#58) sumó 3 lecturas de `auth_group` (42 → 45, C-2) y la mediana ya lo absorbió; la memoria de `758fc2d` (+4,6 KB) queda bajo el piso.
- **Observaciones de la prueba:** El oráculo «`"Educación Continua"` in validacion» es suficiente: en `_tabla_resoluciones.html` (línea 46) el nombre del área solo aparece en las filas. El test ejercita, además del panel de áreas, la resolución del validador y los dos historiales, y el criterio lo exige.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-004 · Imposibilidad de borrar un área

- **Salud:** 98 (`consultas_db` 88, `consultas_lectura` 88). Con los ajustes propuestos, 100.
- **Resultado:** PASSED en los 26 commits desde `29a9106`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** 13 commits PASSED con 8 consultas (`29a9106` a `9d2b77c`) y 13 con 9 (`fe9d8f1` a `de79529`): la consulta de más es una lectura de `auth_group` de `fe9d8f1` (US-08, C-2, E6). La mediana queda en 8,5 y no la absorbe (C-5). Ajeno, 1 de 1: 100 %, N = 90 por el tope.
- **Observaciones de la prueba:** E10: no ganaría historia con C-4 (falla en `da01bef`: lo que prueba llegó con `29a9106`).
- **Qué hacer:**
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90`, porque `fe9d8f1` trae la única consulta que subió desde `9d2b77c`. Quitarlos cuando la métrica dé 100 sin ellos: con un commit más en 9 consultas, la mediana llega a 9.
- **¿Se descarta con certeza?:** Sí: una consulta, una tabla, un commit de otra historia.

#### Caso AC3-005 · Área desactivada en la cuenta

- **Salud:** 91 (`consultas_db` 87, `consultas_lectura` 85, `memoria_peak_mb` 60, `memoria_final_mb` 80). Con los ajustes propuestos, 93.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`; FAILED de `29a9106` a `e61af05` (`NoReverseMatch` de `panel_usuario_nuevo`, US-08).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Desde `eed76db` (45 consultas, 39 lecturas) suben 3: `7770bef` +1 (propio), `5f55e1f` +1 (`solicitudbloque`) y `758fc2d` +1 (`configuracion_parametros`). Ajenos, 2 de 3: 67 %, N = 70. La memoria sube solo en `7770bef` (+99,6 KB de pico, +24,7 KB final): propio (C-3).
- **Observaciones de la prueba:** Las casillas y las áreas del solicitante se leen en Ejecución porque hacen falta mientras el área está desactivada (Nota heredada, sigue cierta).
- **Qué hacer:**
  - A.4: reescribir la Nota `Ajuste de salud:` con `consultas_db:sum_70` y `consultas_lectura:sum_70` (antes `sum_50`), porque `5f55e1f` (+1) y `758fc2d` (+1) traen 2 de las 3 consultas que subió desde `eed76db`; quitar la mención de `d7a12ff`. Quitarlos cuando la métrica dé 100 sin ellos.
  - A.4: en la Nota `Costo explicado:` (+1 en `7770bef`), quitar «Una parte es evitable…» y agregar la memoria propia (+99,6 KB de pico, +24,7 KB final).
- **¿Se descarta con certeza?:** Sí para las consultas (E6).

### AC5: Áreas iniciales como datos cargados

#### Caso AC5-001 · Áreas como registros editables

- **Salud:** 94 (`consultas_db` 92, `consultas_lectura` 91, `memoria_peak_mb` 68, `memoria_final_mb` 86). Con los ajustes propuestos, 95.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`; FAILED de `29a9106` a `e61af05` con `DoesNotExist` (el panel no creó el área: puerta de US-08).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Desde `eed76db` (72 consultas, 64 lecturas) suben 3: `7770bef` +1 (propio), `5f55e1f` +1 y `758fc2d` +1 (C-1). Ajenos, 2 de 3: 67 %, N = 70. La memoria sube solo en `7770bef` (+98,4 KB de pico, +23,6 KB final): propio (C-3). El salto de `d7a12ff` (+1 de `personas_area`) ya lo absorbió la mediana.
- **Observaciones de la prueba:** El caso recorre tres paneles de US-08 y el paso 1 del asistente de US-02 en Ejecución; el criterio lo exige («aparece en las cuentas, el asistente de solicitud y los filtros»).
- **Qué hacer:**
  - A.4: `consultas_db:sum_70` y `consultas_lectura:sum_70`, porque `5f55e1f` (+1) y `758fc2d` (+1) traen 2 de las 3 consultas que subió desde `eed76db`. Quitarlos cuando la métrica dé 100 sin ellos. Es una Nota nueva.
  - A.4: en la Nota `Costo explicado:` (+1 en `7770bef`), quitar «Una parte es evitable…» y agregar la memoria propia (+98,4 KB de pico, +23,6 KB final).
- **¿Se descarta con certeza?:** Sí para las consultas (E6).

#### Caso AC5-002 · Instalación sin áreas fijas

- **Salud:** 100.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`; FAILED de `29a9106` a `e61af05` (puerta de US-08).
- **Veredicto:** Sano.
- **Por qué:** 29 consultas constantes para un listado y dos creaciones; memoria final de 240 a 245 KB.
- **Observaciones de la prueba:** `assert existentes == 0` depende de que la base de pruebas no traiga áreas de una migración de datos; hoy no las trae, y si las trajera el test fallaría por la razón que dice probar.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC5-003 · Validación contra los datos cargados

- **Salud:** 100.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`; FAILED de `29a9106` a `e61af05` (`NoReverseMatch` de `panel_usuarios_cargar`, US-08).
- **Veredicto:** Sano.
- **Por qué:** 6 consultas constantes para revisar la planilla: la vista previa no escribe.
- **Observaciones de la prueba:** No cubre nombres de la planilla que solo difieren en tildes o espacios de un área existente (ADR-05-03, pendiente).
- **Qué hacer:** Nada propio: ADR-05-03 (A.5) ya está registrada.
- **¿Se descarta con certeza?:** Sí, para lo que prueba hoy.

### AC6: Bloques de la jornada reservados para algunas áreas

#### Caso AC6-001 · Restricción de un bloque

- **Salud:** 100.
- **Resultado:** PASSED en 6 commits desde `7770bef` (#65); FAILED antes con `AttributeError` (`Bloque` sin `areas`), anacronismo inevitable.
- **Veredicto:** Sano.
- **Por qué:** 49 consultas en los 6 commits, sin saltos: el editor de bloques no lee `configuracion_parametros` ni lo que cambiaron `5f55e1f` y `758fc2d`. La ventana es corta (C-5), pero la serie es plana.
- **Observaciones de la prueba:** Con el área inactiva, `assert avisos(dom(con_inactiva))` acepta cualquier aviso, también uno de éxito; lo cierra la aserción siguiente (la restricción no cambia). E9: el aviso es el genérico «Escoja una opción válida…», el tema de ADR-05-04, que lista este caso.
- **Qué hacer:** Nada propio: ADR-05-04 (A.5) ya está registrada; cuando se decida, el caso afirma el literal en vez de «hay un aviso».
- **¿Se descarta con certeza?:** Sí: el efecto está afirmado por otra vía.

#### Caso AC6-002 · Bloque exclusivo oculto

- **Salud:** 96 (`consultas_db` 82, `consultas_lectura` 82). Con los ajustes propuestos, 100.
- **Resultado:** PASSED en 6 commits desde `7770bef`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Desde `0ee34aa` (43) sube a 48: `5f55e1f` +2 (`solicitudbloque`) y `758fc2d` +3 (`configuracion_parametros`), los dos de C-1; el objetivo es la mediana de 6 commits (44), que no absorbe el escalón (C-5). Ajenos, 5 de 5: 100 %, N = 90.
- **Observaciones de la prueba:** Ninguna. Los tres asistentes del calendario en Ejecución son la acción bajo prueba.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90`, porque `5f55e1f` y `758fc2d` traen las 5 consultas que subió desde `0ee34aa`. Quitarlos cuando la métrica dé 100 sin ellos.
- **¿Se descarta con certeza?:** Sí (E6).

#### Caso AC6-003 · Rechazo en servidor

- **Salud:** 95 (`consultas_db` 76, `consultas_lectura` 75, `memoria_peak_mb` 98, `memoria_final_mb` 96). Con los ajustes propuestos, 100.
- **Resultado:** PASSED en 6 commits desde `7770bef`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Desde `0ee34aa` (75 consultas, 72 lecturas) sube a 85 y 82: `5f55e1f` +2 y `758fc2d` +8 (`configuracion_parametros`, C-1). Ajenos, 10 de 10: N = 90. Memoria desde `5f55e1f`: +13,8 KB de pico y +12,8 KB final, ambos de `758fc2d`, más que lo que subió (12,7 y 11,8 KB): N = 90. Ninguna de sus consultas lee áreas sin prefetch: el test no llega al paso 3 (E6).
- **Observaciones de la prueba:** El envío manipulado solo afirma `200` sin avanzar; E8 muestra el error «Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros.». Otro `200` (por ejemplo, un error de otra validación) también pasaría, aunque la aserción final (ninguna solicitud) cierra el efecto.
- **Qué hacer:**
  - A.1 (R-1): quitar la Etiqueta QA (Baja) y la Observación QA heredadas: el costo que describen no ocurre en este caso y pasa a AC2-002 (C-7).
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90`, porque `5f55e1f` y `758fc2d` traen las 10 consultas que subió desde `0ee34aa` y `758fc2d` toda la memoria que subió desde `5f55e1f`. Quitarlos cuando la métrica dé 100 sin ellos.
  - A.2: en Verificación, el guion «El envío manipulado retorna `200 OK` sin avanzar al paso 2.» pasa a «El envío manipulado retorna `200 OK` en el paso 1, con `"Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."`», y el `.py` afirma `titulo(dom(manipulado)) == TITULO_PASO_1` y ese literal en `manipulado.content.decode()`.
- **¿Se descarta con certeza?:** Sí (E6, E8).

#### Caso AC6-004 · Usuario con varias áreas

- **Salud:** 98 (`consultas_db` 90, `consultas_lectura` 89). Con los ajustes propuestos, 100.
- **Resultado:** PASSED en 6 commits desde `7770bef`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Desde `5f55e1f` (40 consultas, 37 lecturas) sube 2 en `758fc2d` (`configuracion_parametros`, C-1), en el último commit con código (C-5). Ajenos, 2 de 2: N = 90.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90`, porque `758fc2d` trae las 2 consultas que subió desde `5f55e1f`. Quitarlos cuando la métrica dé 100 sin ellos.
- **¿Se descarta con certeza?:** Sí (E6).

#### Caso AC6-005 · Bloque sin áreas o con áreas inactivas

- **Salud:** 96 (`consultas_db` 81, `consultas_lectura` 79). Con los ajustes propuestos, 100.
- **Resultado:** PASSED en 6 commits desde `7770bef`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Desde `5f55e1f` (21 consultas, 19 lecturas) sube 2 en `758fc2d` (C-1); con un objetivo de 21, +2 consultas bastan para bajar a 81 (conteo sin tolerancia).
- **Observaciones de la prueba:** El `update` que desactiva el área va en Ejecución entre las dos consultas, como pide el caso; suma siempre lo mismo.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90`, porque `758fc2d` trae las 2 consultas que subió desde `5f55e1f`. Quitarlos cuando la métrica dé 100 sin ellos.
- **¿Se descarta con certeza?:** Sí (E6).

#### Caso AC6-006 · Restricción con solicitudes existentes

- **Salud:** 100.
- **Resultado:** PASSED en 6 commits desde `7770bef`.
- **Veredicto:** Sano.
- **Por qué:** 42 consultas en los 6 commits para dos envíos al editor de bloques, sin ningún salto en `5f55e1f` ni en `758fc2d`. Ventana corta (C-5), serie plana.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC6-007 · Restricción en todas las semanas

- **Salud:** 98 (`consultas_db` 92, `consultas_lectura` 91). Con los ajustes propuestos, 100.
- **Resultado:** PASSED en 6 commits desde `7770bef`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Desde `5f55e1f` (73 consultas, 67 lecturas) sube 3 en `758fc2d` (`configuracion_parametros`, C-1; el test consulta tres veces los horarios ofrecidos). Ajenos, 3 de 3: N = 90.
- **Observaciones de la prueba:** El oráculo del aviso arma la fecha con `fecha.day` y `MESES`, así que no depende del día en que corre la medición. Es el test que necesita `Bloqueo` (C-4).
- **Qué hacer:**
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90`, porque `758fc2d` trae las 3 consultas que subió desde `5f55e1f`. Quitarlos cuando la métrica dé 100 sin ellos.
  - A.2 (C-4): importar `Bloqueo` dentro de esta función.
- **¿Se descarta con certeza?:** Sí (E6).

---

## 7. Salud global recalculada

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (sin correcciones, qa-2, 2.2) | 26 | 93/100 |
| Reproducción M1 | 26 | 93/100 (93,00; igual en los 26 tests) |
| Previsión tras el consumo: ajustes de la sección 6 (C-1, C-2 y C-5) en 11 tests; sin `sin_implementacion` ni `posible_falso_positivo` | 26 | 94/100 (94,31) |
| Sin artefactos demostrables: no queda ningún C-n que se pueda quitar además de los anteriores (C-3 es costo propio; C-4 no cambia la salud de este ciclo; C-6 no cambia ningún puntaje; C-7 es documental) | 26 | 94/100 (94,31) |

Como referencia, no como escenario: sin AC1-005 (D-1), la previsión sería 98/100 (98,08, 25 tests).

| Test | Salud | Causa restante |
| --- | --- | --- |
| AC1-005 | 0 | D-1 |
| AC2-002 | 82 | C-3 (`7770bef`: +14 lecturas, +347,8 KB de pico, +36,3 KB final, +21 ms), R-1 (2 de esas 14), memoria de pico de `758fc2d` (8 %, sin ajuste), tiempo de `758fc2d` (supuesto 3) y el tope de los N |
| AC2-003 | 89 | C-3 (`7770bef`: +3 lecturas, +158,3 KB de pico), memoria de pico de `5f55e1f` (11 %, sin ajuste) y memoria final con subidas bajo el piso |
| AC3-002 | 93 | C-3 (`7770bef`: +1, +95,7 KB de pico, +24,7 KB final) |
| AC3-005 | 93 | C-3 (`7770bef`: +1, +99,6 KB de pico, +24,7 KB final) |
| AC5-001 | 95 | C-3 (`7770bef`: +1, +98,4 KB de pico, +23,6 KB final) |

Con R-1 corregido, AC2-002 baja 2 consultas en el ciclo siguiente; el resto de su costo es V y la mediana lo absorberá con los commits siguientes.

**Lo que esto dice de la herramienta.**

- B: `escalonPersistenteDe` mide el escalón como el salto del commit, no como lo que persiste. En la memoria de AC2-002 y AC2-003 elige el pico de `561bba1` (1835 KB), revertido en `72ac1e6`, porque las subidas reales posteriores dejan el mínimo por encima de antes + tolerancia (C-6). Propuesta: tamaño del escalón = mínimo posterior − valor anterior; con eso el escalón sería el de `7770bef`. No cambia ningún puntaje, solo lo que el informe señala.
- B: el pico de +1,8 MB de `561bba1` y `d7a12ff` en 4 tests de US-05, que no se reproduce en un test aislado (E11), es evidencia para P-1, como en US-01, US-04 y US-07.
- Nada para P-2: M4 da un ruido de memoria de 2,76 KB como máximo, bajo el piso de 8 KB.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Destino | Prioridad |
| --- | --- | --- | --- | --- | --- |
| 1 | Rechazar con `404` un identificador de área no numérico | `src/personas/views.py`, `areas()`, línea 150; Observación QA de AC1-005 (commit `de79529`) | D-1 | A.1 | Media |
| 2 | Pasar la Observación QA de AC6-003 a AC2-002 con las cifras de E2 y la línea 390; quitar Etiqueta y Observación de AC6-003 | `.md` de la historia, AC2-002 y AC6-003 | R-1, C-7 | A.1 | Baja |
| 3 | Escribir o reescribir las Notas `Ajuste de salud:` con el N nuevo en 11 tests | `.md`, AC2-002, AC2-003, AC3-002, AC3-004, AC3-005, AC5-001, AC6-002 a AC6-005 y AC6-007 | C-1, C-2, C-5, C-7 | A.4 | Alta |
| 4 | Quitar «Una parte es evitable…» de cuatro Notas `Costo explicado:` y agregar la memoria propia | `.md`, AC2-003, AC3-002, AC3-005 y AC5-001 (y AC2-002 para citar R-1) | C-3, C-7 | A.4 | Media |
| 5 | Importar `CambioArea` y `Bloqueo` dentro de los tests que los usan | `src/personas/tests/test_areas_academicas.py`, AC1-005 y AC6-007 | C-4 | A.2 | Media |
| 6 | Ampliar AC2-003 con el área retirada después de elegirla en el asistente | `.md` y `.py`, AC2-003 | Falso negativo de AC2-003 | A.2 | Media |
| 7 | Afirmar el título del paso 1 y el error del envío manipulado | `.md` y `.py`, AC6-003 | Oráculo débil de AC6-003 | A.2 | Baja |
| 8 | Medir el escalón persistente como lo que persiste | `../qa-metricas/docs/pendientes-calculo-de-salud.md` | C-6 | B | Baja |
| 9 | Sumar el pico de `561bba1` y `d7a12ff` en US-05 a la evidencia de P-1 | `../qa-metricas/docs/pendientes-calculo-de-salud.md`, P-1 | C-6 | B | Baja |
| 10 | Decidir ADR-05-04 (mensaje ante un área inactiva) para cerrar los oráculos de AC2-004, AC3-002 y AC6-001 | `docs/adr/adr-us-05-definicion-de-areas-academicas.md` | Oráculos de AC2-004, AC3-002 y AC6-001 | A.5 | Baja |

---

## 9. Referencias

- Ciclo QA: `docs/tests/qa-1-escribir-casos-de-prueba.md` (6.3, 7.2, 7.3, 8.4 a 8.6), `docs/tests/qa-2-medir-y-generar-el-informe.md` (2.2, 5.5), `docs/tests/qa-3-escribir-el-informe-de-conclusiones.md` (secciones 6 a 13), `docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`, `docs/tests/qa-5-trabajo-entre-ciclos.md` (5.1, 5.3, 5.4).
- ADR: `docs/adr/adr-us-05-definicion-de-areas-academicas.md` (ADR-05-02, ADR-05-03, ADR-05-04, ADR-05-06); `docs/adr/adr-general.md` (ADR-G-03, ADR-G-11).
- Conclusiones hermanas en `de79529`: `informe_us-01_de79529_conclusiones.md` (C-3), `informe_us-02_de79529_conclusiones.md` (R-2, supuestos 2 y 3), `informe_us-04_de79529_conclusiones.md` (C-7), `informe_us-07_de79529_conclusiones.md` (C-5).
- Commits de `main` citados: `e940d8f` (inicio del repositorio), `f6ba198` (#19, US-02 solicitud de reserva), `dc057b4` (#23, US-17 restringir bloques), `78208b6` (#27, US-09), `2865189` (#42, US-10), `8d11c4c` (#43, jornada por semana), `da01bef` (#44, US-03), `29a9106` (#45, US-05 áreas; incluye `c399724`), `b906a21` (#47, documentación de US-10), `b706282` (#48, US-11 historial del validador), `e61af05` (#49, identidad visual), `2aa7fc9` (#51, US-08 usuarios), `561bba1` (#53, US-12), `d7a12ff` (#54, US-02 publicar a solicitantes), `72ac1e6` (#50, US-20 check-out), `0190b2b` (#55, auditoría de interfaz), `9d2b77c` (#57, producción), `fe9d8f1` (#58, US-08 primer administrador), `50acfac` (#59, redacción del despliegue), `63c714a` (#60, auditoría de US-10), `eed76db` (#64, servidor compartido), `7770bef` (#65, bloques por área), `d9c19fc` (#66, casos de prueba), `0ee34aa` (#67, defectos QA del ingreso), `5f55e1f` (#68, defectos QA de la solicitud), `758fc2d` (#69, US-04 marcas de tope), `de79529` (#70, diagramas al día).
- Herramienta: `../qa-metricas/src/domain.js` (`analyze`, `scoreMetric`, `toleranciaRuido`, `minimoEspecialDe`, `limiteCeroDe`, `escalonPersistenteDe`, `aplicarAjusteSaludAPuntaje`), `../qa-metricas/config.json`, `../qa-metricas/docs/pendientes-calculo-de-salud.md` (P-1, P-2).
