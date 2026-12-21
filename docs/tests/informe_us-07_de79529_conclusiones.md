# Conclusiones del cruce: informe US-07 (de79529) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-21 |
| Rama | `fix/casos-prueba` (sobre `main` en `de79529`) |
| Informe analizado | `docs/tests/informe_us-07_de79529.md` (32 tests, 66 commits, salud global 86/100, 0 excluidos por etiqueta) |
| Datos crudos | `docs/tests/1-us-07.csv` (8910 líneas, 20 columnas) |
| Casos documentados | `docs/tests/us-07-panel-de-validacion.md` |
| Implementación de las pruebas | `src/solicitudes/tests/test_validacion_de_solicitudes.py` |
| Código revisado (solo lectura) | `solicitudes/validacion.py` (`cargar`, `_dias_bloqueados`); `solicitudes/views.py` (`puede_validar`, `_envoltorio_validacion`, `panel_validador`); `solicitudes/services.py` (`resolver`, `recordar_confirmaciones`, `MINIMO_MOTIVO`); `solicitudes/models.py` (`Solicitud.clean`); `solicitudes/admin.py`; `solicitudes/urls.py`; `oev/urls.py`; `personas/models.py` (`tiene_rol`, `es_administrador`); `agenda/models.py` (`bloqueos_por_fecha`, `disponibilidad`, `plantilla_semanal`, `jornada`); `src/conftest.py` y `src/utiles_pruebas.py` |
| Motor de salud revisado | `../qa-metricas`: `src/domain.js` y `config.json` |
| Heredado del ciclo anterior | 6 Observaciones QA; 12 Notas `Ajuste de salud:`, 0 `Posible falso positivo:`, 16 `Costo explicado:`, 0 `Depende de ADR` |
| Supuestos | (1) Historia US-07; `de79529` es a la vez el nombre del único informe de la herramienta, su «Último commit», el último commit del CSV y `HEAD` de `main`. (2) Los saltos de memoria de `9d2b77c` se miden contra el último commit anterior al pico global de C-5, no contra los commits del pico. (3) `758fc2d` (PR #69, marcas de tope de US-04) cuenta como código de otra historia (X) aunque toca `solicitudes/validacion.py`: las marcas son un requisito de US-04 que el panel de US-07 solo muestra (ADR-G-04, Aceptado). (4) R-2 tiene una sola Observación QA, la de AC3-001, que nombra a los demás casos; cada uno de los otros conserva su Nota `Costo explicado:` con sus cifras, como hacía el ciclo anterior. (5) Las métricas de tiempo de AC6-001 y AC6-002 no se ajustan: ningún salto supera la tolerancia de 10 ms (sección 10.3: N = 0). (6) Las reproducciones usan SQLite (`DB_ENGINE=sqlite3`) en copias del scratchpad; la herramienta midió con PostgreSQL. Los conteos de consultas coinciden; la memoria absoluta no, pero las diferencias entre commits sí. (7) El árbol de trabajo tiene cambios sin commit que no son de esta sesión (`docs/adr/adr-general.md`, `docs/adr/adr-us-15-checkout-de-constancia.md`, varios `.md` de `docs/tests/`). ADR-G-19 se leyó en esa versión |

Este documento es la única salida del pipeline 3. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta: cada hallazgo lleva su destino y lo aplica el pipeline 4 (`docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`).

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-7)
5. Defectos reales (D-1 a D-3) y observaciones reales menores (R-1 a R-2)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-07? Un **falso positivo de salud** es una métrica baja que no se debe a US-07: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Los veredictos y los destinos son los del pipeline 3 del ciclo QA (`docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, sección 10). Cada punto de «Qué hacer» empieza con su destino: A.1 Observación QA, A.2 corrección por código, A.3 `posible_falso_positivo`, A.4 Nota y ajuste de salud, A.5 ADR, A.6 informe rezagado, B pendientes de la herramienta.

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n, con su tipo: FP, X, V, documental u operativo) y cada test las cita. Los defectos reales son D-n y las observaciones reales menores R-n (sección 5).

---

## 2. Resumen

1. **Los 32 tests quedan en cuatro veredictos.** Sano: 3 (AC5-003, AC5-004, AC5-006). Resultado real, salud FP: 10 (AC1-002, AC1-003, AC1-005, AC2-001 a AC2-005, AC6-001, AC6-002). Defecto real: 18 (AC1-001 por R-1; AC1-006 por D-3; AC6-003 y AC6-005 por D-1 y D-2; 14 tests de AC3 a AC6 por R-2). Posible FP del resultado: 1 (AC1-004). Ninguno es Resultado real con costo necesario ni No implementado.
2. **Hay tres defectos reales y dos costos evitables.** D-1 (Alta, AC6-003): las solicitudes pendientes no vencen. E3 en `de79529` deja una pendiente llegar a su fecha: `recordar_confirmaciones` devuelve 0, sigue `PENDIENTE`, sin `resuelta_por` ni motivo, y al día siguiente desaparece del panel sin rechazo. D-2 (Alta, AC6-005): el solicitante no recibe aviso, porque el vencimiento no existe (E3: 0 correos). D-3 (Media, AC1-006): `GET /validador/` responde `500` (`IndexError` en `solicitudes/validacion.py:61`) un sábado o domingo si todas las pendientes desde hoy son de ese fin de semana (E1). R-1 (Baja, AC1-001): el panel lee dos veces `agenda_bloqueo` (E4: 15 consultas, 14 con la corrección). R-2 (Baja, AC3-001): cada `POST` a `resolver_solicitud` consulta dos veces los grupos de la cuenta (E5: 10 consultas, 9 con la corrección).
3. **La mayor causa de la salud baja es código de otras historias, no una regresión de US-07.** El asistente de US-02 dentro de AC6-001 y AC6-002 trae +19 consultas (C-2) y los bloques por área de US-05 (`7770bef`) suben +1 consulta y unos +80 KB de pico a los 9 tests del panel (C-1). La única subida propia y evitable es R-2: +1 consulta por `POST` desde `fe9d8f1`, que deja 13 tests entre 93 y 98 y AC6-004 en 87.
4. **La salud global es 86 en la herramienta, 85,75 en la reproducción M1 y 89,66 prevista tras el consumo.** M1 reproduce los 32 tests y las 352 métricas sin diferencias. Sin los artefactos demostrables queda en 88,25: quitar el resto de C-1 y C-2 la sube a 90,56, y poner AC1-006 en 0 la baja, porque su 74 sale de la corrida fallida (C-4).
5. **Hay un posible falso positivo del resultado: AC1-004.** Falla desde `758fc2d` porque recorre `/solicitar/validacion/`, una ruta que ese commit quitó (E6: `404`). El control de acceso que prueba se cumple. Se corrige el guion (A.2).
6. **Lo heredado cambia poco.** De las 6 Observaciones QA, la de AC1-004 ya no corresponde (el nombre de ruta duplicado se quitó en `758fc2d`), la de AC1-006 se precisa y las de AC1-001, AC3-001, AC6-003 y AC6-005 siguen, con el commit y las líneas al día. De las 12 Notas `Ajuste de salud:`, se quita la de AC1-004 y se vuelven a proponer las otras 11 con N nuevos: `memoria_peak_mb` sube de `sum_50` a `sum_90` en 8 tests del panel y a `sum_80` en AC1-005; `memoria_final_mb` de AC6-001 baja de `sum_70` a `sum_40`, y AC6-002 suma `memoria_final_mb:sum_40`. Las 16 Notas `Costo explicado:` siguen siendo ciertas; les falta nombrar `consultas_db`. No hay `Posible falso positivo:` heredados.
7. **Sin riesgos operativos.** El CSV no tiene filas ajenas a la primera línea de `main` (script 12.3: 0 de 8909) y la huella de integridad de 61 archivos no cambió.

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación en Python de `analyze`, `scoreMetric`, `toleranciaRuido`, `minimoEspecialDe`, `limiteCeroDe`, `puntajeEvolutivo` y `aplicarAjusteSaludAPuntaje` con `config.json`, sobre los 66 commits de la primera línea de `main` | 32 de 32 saludes y 352 de 352 puntajes de métrica iguales al informe. Global 85,75, que el informe muestra como 86. El `.md` no trae etiquetas del campo 8, así que no hay exclusiones. Con la reimplementación se calcularon los N y la sección 7 |
| M2 | Serie por commit de cada métrica (12.1) y clasificación de cada salto con `git show --stat` | Consultas del panel: +3 en `8d11c4c` (V y R-1, absorbido por la mediana) y +1 en `7770bef` (X). Resolución: +1 por `POST` en `fe9d8f1` (R-2). Asistente: +8 en `d7a12ff`, +1 en `63c714a`, +4 en `7770bef`, +6 en `758fc2d` (X). Pico de memoria del panel: +75 a +80 KB en `7770bef`, +10 a +14 KB en `9d2b77c`, +8 a +11 KB en `758fc2d`, +11,5 KB en `e61af05` (solo AC1-005), todos X. Pico global de unos 1,8 MB entre `561bba1` y `9d2b77c` (FP, C-5) |
| M3 | Tramos de resultado por commit con su mensaje de error (12.2) | ERROR de colección en los 16 primeros commits (`e940d8f` a `aacc396`); `TypeError: Solicitud() got unexpected keyword arguments: 'fecha'` de `f6ba198` a `b7b9a84`; en `78208b6` el panel leía JSON (`KeyError`, `NoReverseMatch: resolver_solicitud`); de `124ae67` a `9e699cd` cambios de literales y de formato. Fallos persistentes del oráculo: AC1-006 desde `124ae67`, AC6-003 y AC6-005 desde `da01bef`. AC1-004 falla desde `758fc2d` (C-3, C-4) |
| M4 | Ruido de memoria sobre código idéntico: 237 pares de commits consecutivos que no cambian `src/` fuera de las pruebas | `memoria_peak_mb`: mediana 0,58 KB, p90 1,52, p99 2,40, máximo 2,78; ningún par supera 8 KB. `memoria_final_mb`: mediana 0,60 KB, máximo 2,78. La tolerancia de 8 KB cubre el ruido: se descarta la hipótesis «ruido de memoria sobre el piso» |
| M5 | Lectura completa de los 32 casos del `.md`, las 32 funciones del `.py` y el código de `main` que ejercitan | Fases bien ubicadas, salvo la segunda ruta de AC1-004 (C-3). AC2-001 a AC2-005 agrupan y ordenan en el test lo que el navegador hace (ADR-G-13). AC3-003 simula la concurrencia en secuencia (ADR-G-12). El `src/` de la rama es el de `de79529`: solo difieren las pruebas, `src/conftest.py`, `src/utiles_pruebas.py` y `src/uso/checkout/README.md` |
| E1 | Script Django en `de79529`: pendiente pasada con `update()` a una fecha de fin de semana y reloj fijado | Sábado con pendiente del sábado: `cargar()` lanza `IndexError` en `solicitudes/validacion.py:61` (`hasta = semanas[-1] + timedelta(days=4)`) y `GET /validador/` responde `500`. Sábado con pendiente del domingo: `500`. Domingo con pendiente del domingo: `500`. Domingo con la del sábado: `200` (ya no entra en `fecha__gte=hoy`). Viernes con la del sábado: `200`. Sábado con una del sábado y otra del lunes siguiente: `200`, y `cargar()` entrega las dos en `solicitudes`, con `semanas = ['2027-01-11']`. Sábado sin pendientes: `200` |
| E2 | La fecha de una pendiente se puede llevar a un sábado | `full_clean()` de una solicitud existente con fecha de sábado no falla (`Solicitud.clean` valida la fecha solo con `not self.pk`, `models.py:297`), y `fecha` no está en `readonly_fields` de la administración |
| E3 | Pendiente con fecha F y reloj en F a las 10:00; después en F + 1 | En F: `recordar_confirmaciones` devuelve 0, la solicitud sigue `PENDIENTE`, sin `resuelta_por` y con motivo vacío, y no sale ningún correo. Sigue en el panel. Aprobarla lanza «La reserva es para hoy o ya pasó…» (`services.py:477`). En F + 1: sigue `PENDIENTE`, ya no está en el panel, 0 correos |
| E4 | Consultas y memoria de `GET /validador/` en `de79529` | 15 consultas, como el CSV: sesión, usuario, `auth_group`, solicitud, solicitud-bloque, acompañantes, `agenda_bloqueo`, bloques, áreas (prefetch), bloques, **`agenda_bloqueo` de nuevo**, bloques, áreas y dos de solicitudes. Con `bloqueos_por_fecha` leído una sola vez: 14. Sin el prefetch de áreas de `7770bef`: 14 consultas y 77 KB menos de pico |
| E5 | Consultas de `POST /validacion/<id>/resolver/` y del historial en `de79529` | Validador: `200`, 10 consultas, 2 de ellas a `auth_group`. Solicitante y personal de apoyo: `302`, 4 consultas, 2 a `auth_group`. Historial: 10 consultas, 3 a `auth_group`, con un par idéntico. Con `tiene_rol(Rol.ADMINISTRADOR, Rol.VALIDADOR)` en `puede_validar`: 9 consultas en el `POST` (1 a `auth_group`) y 9 en el historial |
| E6 | Rutas en `de79529` | `reverse("panel_validador")` = `/validador/`; `GET /solicitar/validacion/` responde `404`: la ruta se quitó en `758fc2d` |
| E7 | Serie por commit fuera de pytest: `git archive` de 12 commits más `de79529`, cada uno con el `utiles_pruebas.py` de la rama | Panel (consultas): 11 en `2865189`, 14 en `8d11c4c` a `eed76db`, 15 desde `7770bef`; pico 298,6 → 374,1 KB en `7770bef`. Asistente, envío del paso 3: 22, 24 en `8d11c4c`, 32 en `d7a12ff`, 33 en `63c714a`, 37 en `7770bef`, 43 en `758fc2d`. Resolución: 9 consultas con 1 a `auth_group` hasta `9d2b77c`, 10 con 2 desde `fe9d8f1`. `/solicitar/validacion/`: `200` hasta `5f55e1f`, `404` desde `758fc2d`. Todos los saltos de consultas coinciden con el CSV |
| P1 | `pytest -m us07` tres veces en la copia, con SQLite y por turnos | Las tres: 4 failed (AC1-004, AC1-006, AC6-003, AC6-005) y 28 passed, de 12 a 14 s. Coincide con la última columna del informe |

**Límites del método.**

- SQLite frente a PostgreSQL: los conteos de consultas coinciden con el CSV, pero la memoria absoluta no (E4 da 377 KB de pico en el panel; el CSV, unos 635 KB). Solo se comparan diferencias entre commits: E7 da +75,5 KB en `7770bef` y el CSV, +75 a +80 KB.
- Los tiempos no se reproducen: el equipo es compartido (3.1). Los saltos de tiempo salen solo del CSV.
- Lo que dibuja el navegador (Alpine) no se puede comprobar con estas herramientas (ADR-G-13). En particular, E1 muestra que `cargar()` entrega una pendiente de sábado cuando hay otra posterior, pero no si el panel la dibuja, porque la grilla es de lunes a viernes.
- D-1 y D-2 se confirman por ausencia: ningún archivo de `src/` implementa el vencimiento (búsqueda en el código y E3). No hay un texto de motivo automático con que comparar.
- Las memorias de las reproducciones incluyen lo que Django inicializa al primer uso; por eso se miden siempre en la misma secuencia de peticiones.

---

## 4. Causas transversales

### C-1. Código de otras historias en el panel del validador (X)

**Qué pasa.** Los 9 tests que abren el panel en la Ejecución (AC1-001, AC1-002, AC1-003, AC1-005 y AC2-001 a AC2-005) pagan costos que no son de US-07: los bloques por área de US-05 (`7770bef`, PR #65: `plantilla_semanal` y `jornada` hacen `prefetch_related("areas")`), la puesta en producción (`9d2b77c`, PR #57: whitenoise y `settings`), las marcas de tope de US-04 (`758fc2d`, PR #69) y, en AC1-005, la identidad visual (`e61af05`, PR #49: plantillas base y htmx). AC1-004 también abre el panel y recibe `7770bef`.

**Tests afectados.** AC1-001, AC1-002, AC1-003, AC1-005, AC2-001 a AC2-005 y AC1-004.

**Evidencia.**

- Consultas: +1 en `7770bef` en los 9 tests (14 → 15; 15 → 16 en AC1-002). Es el único salto desde el objetivo, así que la subida es 1 de 1 ajena.
- Pico de memoria (KB):

  | Test | Objetivo → último | `9d2b77c` | `7770bef` | `758fc2d` | Otros | Ajeno / subida |
  | --- | --- | --- | --- | --- | --- | --- |
  | AC1-001 | 534,4 → 634,7 (+100,4) | +10,7 | +79,1 | +9,5 | | 99,3 / 100,4 = 99 % |
  | AC1-002 | 537,3 → 634,9 (+97,6) | +11,9 | +80,4 | | | 92,3 / 97,6 = 95 % |
  | AC1-003 | 560,4 → 645,1 (+84,6) | | +75,1 | +9,2 | | 84,3 / 84,6 = 100 % |
  | AC1-005 | 570,2 (mínimo especial) → 691,9 (+121,7) | +14,0 | +77,3 | | `e61af05` +11,5 | 102,8 / 121,7 = 84 % |
  | AC2-001 | 554,9 → 653,3 (+98,4) | +10,3 | +78,2 | +8,4 | | 96,9 / 98,4 = 98 % |
  | AC2-002 | 546,9 → 642,5 (+95,6) | +10,1 | +78,1 | +8,2 | | 96,4 / 95,6 > 100 % |
  | AC2-003 | 546,8 → 643,9 (+97,1) | +9,8 | +78,0 | +11,4 | | 99,2 / 97,1 > 100 % |
  | AC2-004 | 543,2 → 643,1 (+99,9) | +11,7 | +79,8 | +10,0 | | 101,5 / 99,9 > 100 % |
  | AC2-005 | 544,1 → 641,9 (+97,9) | +11,7 | +78,3 | | | 90,0 / 97,9 = 92 % |

  La tolerancia de `memoria_peak_mb` es 8,2 KB en todos. La única bajada propia es `8d11c4c` (de −19 a −27 KB), anterior a todos los saltos ajenos; por eso en tres tests lo ajeno supera la subida.
- `memoria_final_mb` del panel queda entre 92 y 100 sin ningún salto mayor que la tolerancia: no hay parte ajena que se pueda medir.
- E4: sin el prefetch de áreas, el panel hace 14 consultas y 77 KB menos de pico. E7: el panel pasa de 14 a 15 consultas y de 298,6 a 374,1 KB en `7770bef`.

**Cómo comprobarlo.** Script 12.1 sobre cualquiera de los 9 tests; `git show --stat 7770bef -- src/agenda/models.py`; E4 sin el prefetch.

**Destino.** A.4 en los 9 tests: `consultas_db:sum_90` y `consultas_lectura:sum_90` (1 de 1 consulta ajena), `memoria_peak_mb:sum_90` (de 92 % a más de 100 %, tope 90) y `memoria_peak_mb:sum_80` en AC1-005 (84 %). Nota nueva en cada caso con sus cifras (sección 6). En AC1-004 no hay ajuste, porque va a A.2 (C-3) y su último valor sale de una corrida fallida (C-4).

### C-2. El asistente de US-02 en la Ejecución de AC6-001 y AC6-002 (X)

**Qué pasa.** AC6-001 y AC6-002 envían el paso 3 del asistente de US-02, porque el criterio es lo que pasa al enviar. Ese envío es la acción bajo prueba y no se puede mover a Setup. Desde que el objetivo se asentó, todo lo que subió viene de otras historias: la revisión del horario de US-02 (`d7a12ff`, PR #54), la auditoría de US-10 (`63c714a`, PR #60), los bloques por área de US-05 (`7770bef`) y las lecturas de `Parametros` de las marcas de US-04 (`758fc2d`). Los costos de US-02 son R-1 y R-2 de `informe_us-02_de79529_conclusiones.md`, evitables para US-02 pero ajenos para US-07.

**Tests afectados.** AC6-001 y AC6-002.

**Evidencia.**

- Consultas (iguales en los dos): objetivo 24 → último 43 (+19); `d7a12ff` +8, `63c714a` +1, `7770bef` +4, `758fc2d` +6: 19 de 19 ajenas. Lecturas: 21 → 40, los mismos saltos. Antes del objetivo, `2865189` +2 y `8d11c4c` +2 ya están absorbidos.
- Pico (KB): AC6-001 393,9 → 432,6 (+38,7) con `d7a12ff` +11,0, `7770bef` +9,8 y `758fc2d` +12,0, es decir 32,8 de 38,7 (85 %); AC6-002 394,6 → 431,6 (+37,1) con +10,1, +10,8 y +12,5, es decir 33,4 de 37,1 (90 %).
- Memoria final (KB): AC6-001 66,8 → 94,9 (+28,0), solo `758fc2d` +10,9 sobre la tolerancia (39 %); AC6-002 67,3 → 93,5 (+26,3), `758fc2d` +11,8 (45 %).
- Tiempo de Ejecución: de 0,024 a 0,043 s (63 y 62 puntos); `d7a12ff` +9,6 y +9,2 ms, `7770bef` +4,4 y +4,6 ms, `758fc2d` +5,2 ms. Ninguno supera la tolerancia de 10 ms.
- Duplicadas: 3 → 4 (`2865189`) → 5 (`8d11c4c`) → 10 (`d7a12ff`) → 12 (`7770bef`) → 17 (`758fc2d`). No entran en la salud. Son las del envío del paso 3 que el informe de US-02 atribuye a sus R-1 y R-2.
- E7: el envío del paso 3 hace 22, 24, 32, 33, 37 y 43 consultas en `2865189`, `8d11c4c`, `d7a12ff`, `63c714a`, `7770bef` y `758fc2d`.

**Cómo comprobarlo.** Script 12.1 sobre `test_ac6_001`; E7; `informe_us-02_de79529_conclusiones.md`, R-1 y R-2.

**Destino.** A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90` en los dos; `memoria_peak_mb:sum_80` en AC6-001 y `sum_90` en AC6-002; `memoria_final_mb:sum_40` en los dos. El tiempo queda en la Nota, sin ajuste (supuesto 5). La Nota dice que los ajustes se revisan cuando US-02 corrija sus R-1 y R-2.

### C-3. Tramos anacrónicos, cambios de formato y una prueba desactualizada (FP)

**Qué pasa.** Antes de cada funcionalidad, los tests fallan por lo que todavía no existía. Además, AC1-004 falla en los dos últimos commits porque todavía recorre `/solicitar/validacion/`, que `758fc2d` quitó.

**Tests afectados.** Los 32 en el tramo anacrónico; AC1-004 en el tramo final.

**Evidencia.**

- `e940d8f` a `aacc396` (16 commits): ERROR (`ImportError: No module named 'oev.settings'` o error de colección).
- `f6ba198` a `b7b9a84`: `TypeError: Solicitud() got unexpected keyword arguments: 'fecha'`; AC6-001 y AC6-002 con `assert 200 == 302`.
- `78208b6`: el panel leía un JSON (`KeyError: 'bloques'`, `'fecha'`); `NoReverseMatch: resolver_solicitud`; `ImportError: recordar_confirmaciones` en AC6-003 y AC6-005 de `78208b6` a `8d11c4c`.
- `124ae67` a `9e699cd`: literales y formatos anteriores (`'Esta solicit...a o retirada.'`, `'Para rechaza...al encargado.'`, `'Sus bloques ... los obtiene.'`, `asignada_a_id`, `KeyError: 'reservadas'`).
- AC1-003 falla de `09db5d1` a `0036d3b` porque el bloque desactivado no estaba en `bloques`; pasa desde `8d11c4c`, que trae `6531049`.
- AC1-004 pasa de `2aa7fc9` a `5f55e1f` (19 commits) y falla en `758fc2d` y `de79529` con `assert (200 == 200 and 404 == 200)` (E6).

**Cómo comprobarlo.** Script 12.2 sobre cada test; E6.

**Destino.** Nada para los tramos anacrónicos: son inevitables y no alteran el objetivo, que sale solo de las PASSED. A.2 para AC1-004: el guion nuevo está en su caso (sección 6).

### C-4. Un último commit fallido se puntúa con su corrida fallida (FP)

**Qué pasa.** Si el último commit de un test falla, la herramienta toma los valores de esa corrida fallida y los compara con el objetivo de las PASSED. Un test que hoy falla puede quedar con salud alta.

**Tests afectados.** AC1-006 (74) y AC1-004 (90). AC6-003 y AC6-005 quedan en 0 porque no tienen ninguna PASSED.

**Evidencia.**

- AC1-006 tiene una sola PASSED, en `78208b6`, donde el panel leía un JSON y no la base (C-3): su objetivo es de 4 consultas. Desde `124ae67` falla siempre con «El panel responde 500…». Su 74 sale de comparar 6 consultas de la corrida que termina en `500` contra esas 4, y de `memoria_final_mb` con la tolerancia tope de 102,4 KB, porque tiene menos de 3 PASSED.
- AC1-004 tiene `memoria_peak_mb` en 0: el último valor (958,3 KB) es de la corrida fallida de `de79529`; el objetivo (738,0 KB) es de las 19 PASSED.

**Cómo comprobarlo.** M1: `score_metric` usa `vals[-1]` aunque `ok[-1]` sea falso, igual que `scoreMetric` de `domain.js`.

**Destino.** B: pendiente nuevo en `../qa-metricas/docs/pendientes-calculo-de-salud.md`: un test cuyo último commit falla no debería tener una salud comparable a la de uno que pasa (salud 0, o marca aparte), y un objetivo que sale de una sola PASSED debería marcarse como no asentado. En el informe se ve en la sección 7 (fila «AC1-006 en 0»).

### C-5. Pico global de memoria de unos 1,8 MB (FP)

**Qué pasa.** La memoria de 24 tests sube a la vez unos 1,8 MB y vuelve en `9d2b77c`. Empieza en `72ac1e6` (PR #50) en la mayoría, en `561bba1` (PR #53) en AC4-003 y AC4-004, y en `d7a12ff` en AC4-005. Los tests que envían el asistente (AC6-001, AC6-002) no lo tienen. Es lo mismo que C-7 de `informe_us-04_de79529_conclusiones.md`: algo que se inicializa al primer uso dentro de la Ejecución.

**Tests afectados.** 24 tests, en `memoria_peak_mb` y `memoria_final_mb`.

**Evidencia.** AC1-001: 522 KB en `d7a12ff`, 2358 en `72ac1e6`, 2367 y 2366 en `0190b2b` y `725d165`, 532 en `9d2b77c`. AC4-003: 592 en `be6edc7`, 2425 en `561bba1`, 595 en `9d2b77c`. M1 sin esos valores (154 valores de 24 tests reemplazados por el anterior): ninguna salud cambia.

**Cómo comprobarlo.** Script 12.1 sobre `test_ac1_001` y `test_ac4_003` entre `2aa7fc9` y `fe9d8f1`.

**Destino.** B: evidencia para P-1 (test de control vacío por commit). Sin ajuste: no mueve ninguna salud.

### C-6. Lo heredado quedó desactualizado (documental)

**Qué pasa.** Lo heredado se escribió sobre `d9c19fc` y con la versión anterior de la herramienta.

**Tests afectados.** AC1-001, AC1-004, AC1-006, AC3-001, AC6-003, AC6-005 (Observaciones QA); los 12 casos con `Ajuste de salud:`; los 16 con `Costo explicado:`; AC5-006 (ADR-G-19).

**Evidencia.**

- La Observación QA de AC1-004 describe un nombre de ruta registrado dos veces; desde `758fc2d` `solicitudes/urls.py` ya no tiene `validacion/` (E6).
- La de AC1-006 dice que el panel cae «todo el fin de semana»; E1 muestra que cae solo mientras todas las pendientes desde hoy son de ese fin de semana.
- Las de AC1-001 y AC3-001 citan `d9c19fc` y, en AC3-001, las líneas 59 y 103 de `views.py`, que hoy son 62 y 108.
- Las 12 Notas de ajuste tienen las cifras de `d9c19fc` (por ejemplo, +213 KB de pico en AC6-001, que hoy sube 38,7 KB).
- Las 16 Notas `Costo explicado:` nombran solo `consultas_lectura`; `consultas_db` sube igual.
- ADR-G-19 (Propuesto) dice que «US-11 no tiene documento de casos»; en esta rama existe `docs/tests/us-11-historial-de-solicitudes-validador.md` (`765ae75`).

**Cómo comprobarlo.** Comparar cada texto citado con E1, E4 a E6 y `grep -n` en `de79529`.

**Destino.** A.1 (actualizar o quitar las Observaciones QA), A.4 (reescribir las Notas) y A.5 (contexto de ADR-G-19). El detalle está en cada caso de la sección 6.

### C-7. Operativo

**Qué pasa.** Nada que afecte a la medición.

**Tests afectados.** Ninguno.

**Evidencia.** Script 12.3: 8909 filas, 0 con un commit fuera de la primera línea de `main`; 66 commits y 32 tests, los mismos del informe. La huella de 61 archivos (`docs/tests/*.md`, `*.csv`, `docs/adr/*.md`, `src/conftest.py`, `src/utiles_pruebas.py`) se mantuvo durante la sesión. El árbol tiene cambios sin commit de otras sesiones o del usuario (supuesto 7).

**Cómo comprobarlo.** Script 12.3; `LC_ALL=C sha256sum -c` sobre la huella.

**Destino.** Nada.

---

## 5. Defectos reales y observaciones reales menores

### D-1. Las solicitudes pendientes no vencen (Alta). Caso AC6-003

**Qué pasa.** Una solicitud que nadie resolvió sigue `PENDIENTE` después de su fecha: no queda rechazada, no tiene motivo automático y sale del panel sin resolverse. AC6 lo exige y ADR-07-03 (Aceptado) eligió el vencimiento automático. AC6-003 falla con la misma aserción («La solicitud vencida sigue pendiente») en los 27 commits desde `da01bef`, el primero que tiene `recordar_confirmaciones`.

**Causa.** Ningún archivo de `src/` implementa el vencimiento. `recordar_confirmaciones` (`solicitudes/services.py:616`) solo trabaja con las aceptadas, y `resolver` (`services.py:449`) impide aprobar una solicitud con fecha de hoy o pasada (`services.py:477`), pero no la rechaza.

**Reproducción.** E3: en la fecha F, `recordar_confirmaciones` devuelve 0, la solicitud sigue `PENDIENTE` sin `resuelta_por` ni motivo y sigue en el panel; aprobarla falla con «La reserva es para hoy o ya pasó…». En F + 1 sigue `PENDIENTE` y ya no está en el panel.

**Corrección.** Que la tarea programada rechace las pendientes cuya fecha llegó, con un motivo automático y sin validador, y las saque de la bandeja (ADR-07-03). Quien lo implemente escribe en el caso el texto literal del motivo.

**Impacto.** AC6 no se cumple: el solicitante queda con una solicitud pendiente para siempre. Sí se cumple que ninguna solicitud se aprueba sola.

**Destino.** A.1 (Alta): la Observación QA heredada de AC6-003 sigue; se agrega que se reprodujo en `de79529`.

### D-2. El solicitante no recibe aviso de la solicitud vencida (Alta). Caso AC6-005

**Qué pasa.** Cuando una pendiente llega a su fecha sin resolverse, no sale ningún correo. AC6-005 falla con «No se avisó la solicitud vencida» en los 27 commits desde `da01bef`.

**Causa.** La de D-1: el vencimiento no existe, así que tampoco su aviso.

**Reproducción.** E3: 0 correos en F y en F + 1.

**Corrección.** Al vencer cada solicitud, enviar al solicitante un correo con el motivo automático guardado, en la misma tarea de D-1.

**Impacto.** El solicitante no se entera de que su solicitud no se atendió.

**Destino.** A.1 (Alta): la Observación QA heredada de AC6-005 sigue; se agrega que se reprodujo en `de79529`.

### D-3. El panel responde 500 en un fin de semana cuyas pendientes son solo de ese fin de semana (Media). Caso AC1-006

**Qué pasa.** Si hoy es sábado o domingo y todas las pendientes con fecha desde hoy son de ese fin de semana, `GET /validador/` responde `500`. Se llega a ese estado al cambiar la fecha de una pendiente desde la administración de Django. Con otra pendiente de una semana posterior el panel abre. AC1-006 falla así desde `124ae67` (43 commits).

**Causa.** `cargar` (`solicitudes/validacion.py`) hace partir las semanas en el lunes siguiente cuando hoy es fin de semana (línea 48), pero toma las pendientes con `fecha__gte=hoy` (línea 51). Si la última pendiente es de este fin de semana, su lunes es anterior a `primera`, la lista `semanas` queda vacía y `semanas[-1]` falla (línea 61). `Solicitud.clean` valida la fecha solo al crear (`solicitudes/models.py:297`) y la administración permite cambiarla.

**Reproducción.** E1: `500` el sábado con una pendiente del sábado o del domingo y el domingo con una del domingo; `200` el domingo con una del sábado, el viernes, el sábado con una del sábado más otra del lunes siguiente, y sin pendientes. E2: `full_clean()` acepta un sábado en una solicitud existente.

**Corrección.** Validar la fecha también al editar una solicitud, y que `cargar` tome las pendientes desde `primera` o tolere una lista de semanas vacía.

**Impacto.** El validador se queda sin panel mientras dure ese estado, como mucho un fin de semana. Solo se alcanza desde la administración. No se pierden datos.

**Destino.** A.1 (Media): la Observación QA heredada sigue. Se precisan el primer guion («si hoy es sábado o domingo y todas las pendientes desde hoy son de ese fin de semana») y el impacto («mientras dure ese estado», en vez de «todo el fin de semana»), y se agrega E1.

### R-1. El panel lee dos veces los bloqueos del mismo rango (Baja). Caso AC1-001

**Qué pasa.** Cada apertura del panel hace dos veces el mismo `SELECT` sobre `agenda_bloqueo`. Llega a `main` en `8d11c4c` (PR #43, con `6531049`): las consultas del panel suben +3 y las duplicadas de 0 a 1. La mediana ya lo absorbió, así que no baja la salud; las duplicadas (1) están dentro del límite de 2.

**Causa.** `cargar` (`solicitudes/validacion.py`) llama a `disponibilidad(primera, hasta)` (línea 78) y a `_dias_bloqueados(primera, hasta)` (línea 83). Las dos llaman a `bloqueos_por_fecha` (`agenda/models.py:328`) con el mismo rango.

**Reproducción.** E4: 15 consultas, con `agenda_bloqueo` dos veces; con los bloqueos leídos una sola vez, 14.

**Corrección.** Leer los bloqueos una vez en `cargar` y pasárselos a las dos.

**Impacto.** Una consulta menos por apertura del panel. No cambia lo que se muestra.

**Destino.** A.1 (Baja): la Observación QA heredada de AC1-001 sigue; cambiar «`main` (`d9c19fc`)» por «`main` (`de79529`)». Las líneas 78 y 83 siguen siendo correctas.

### R-2. Validar consulta dos veces los roles de la cuenta (Baja). Caso AC3-001

**Qué pasa.** Desde `fe9d8f1` (PR #58, US-08), cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces: +1 consulta y +1 lectura por `POST`. Lo pagan 16 tests y baja la salud de 14 (AC5-004 y AC5-006 lo absorben en la mediana). El historial de validación (US-11) hace además un `SELECT … auth_group` idéntico al anterior.

**Causa.** `puede_validar` (`solicitudes/views.py:62`) evalúa `es_administrador` y después `tiene_rol(Rol.VALIDADOR)`, cada uno con su consulta (`personas/models.py:156` y `163`). `_envoltorio_validacion` (`views.py:108`) vuelve a llamar a `es_administrador`, y `tiene_rol` no guarda el resultado.

**Reproducción.** E5: `POST` de validador con 10 consultas, 2 a `auth_group`; con `tiene_rol(Rol.ADMINISTRADOR, Rol.VALIDADOR)`, 9 y 1. Solicitante y apoyo: 4 consultas, 2 a `auth_group`. Historial: 10 consultas, 3 a `auth_group`; con la corrección, 9. E7: 9 → 10 consultas en `fe9d8f1`.

**Corrección.** `tiene_rol(Rol.ADMINISTRADOR, Rol.VALIDADOR)` resuelve los dos roles en una sola consulta (sin olvidar `is_active`), o guardar los roles de la cuenta durante la petición.

**Impacto.** Una consulta menos por resolución y otra en el historial. No cambia quién puede validar.

**Destino.** A.1 (Baja): la Observación QA heredada de AC3-001 sigue; cambiar «línea 59» por «línea 62» y «línea 103» por «línea 108», y «Es la lectura de más que tienen 16 tests de AC3 a AC6» por «La pagan 16 tests de AC3 a AC6; baja la salud de 14». No se ajusta (10.3).

---

## 6. Análisis test por test

### AC1: Listado de solicitudes pendientes

#### Caso AC1-001 · Datos de cada solicitud pendiente

- **Salud:** 90. `consultas_db` 86, `consultas_lectura` 86, `memoria_peak_mb` 31, `memoria_final_mb` 93. Con los ajustes propuestos: 98.
- **Resultado:** pasa en 38 de 66 commits, desde `09db5d1`; antes, C-3 (`KeyError: 'bloques'` en `78208b6`).
- **Veredicto:** Defecto real (R-1). La salud baja por C-1.
- **Por qué:** es el caso que lleva R-1: el `GET` del panel repite la lectura de `agenda_bloqueo` (E4) y tiene 1 duplicada desde `8d11c4c`, ya absorbida. Lo que baja la salud es ajeno: +1 consulta en `7770bef` (14 → 15) y un pico de 534,4 a 634,7 KB, del que 99,3 KB vienen de `9d2b77c` (+10,7), `7770bef` (+79,1) y `758fc2d` (+9,5). La memoria final sube 12 KB sin ningún salto mayor que 8,2 KB.
- **Observaciones de la prueba:** ninguna. Verifica el contrato de datos del panel (ADR-G-13).
- **Qué hacer:**
  - A.1 (R-1): la Observación QA (Baja) sigue; cambiar «`d9c19fc`» por «`de79529`».
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90`, porque 1 de 1 consulta de la subida viene de `7770bef`; `memoria_peak_mb:sum_90`, porque 99,3 de 100,4 KB son de `9d2b77c`, `7770bef` y `758fc2d` (99 %, tope 90). Reescribir la Nota de ajuste con estas cifras; el ajuste heredado era `memoria_peak_mb:sum_50`.
- **¿Se descarta con certeza?:** sí. E4 reproduce la consulta de `7770bef` y E7 su memoria; los saltos de `9d2b77c` y `758fc2d` aparecen a la vez en los 9 tests del panel.

#### Caso AC1-002 · Solo solicitudes pendientes por resolver

- **Salud:** 90. `consultas_db` 87, `consultas_lectura` 87, `memoria_peak_mb` 33, `memoria_final_mb` 97. Con los ajustes: 99.
- **Resultado:** pasa en 38 commits, desde `09db5d1`; en `124ae67` a `9e699cd` fallaba con `KeyError: 'reservadas'` (formato anterior, C-3).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** lee además las reservadas del calendario, por eso su objetivo es 15 y no 14; `7770bef` lo lleva a 16. El pico sube 97,6 KB (537,3 → 634,9), con `9d2b77c` +11,9 y `7770bef` +80,4; aquí `758fc2d` no supera la tolerancia. Lo ajeno es el 95 %.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90` (1 de 1 ajena) y `memoria_peak_mb:sum_90` (92,3 de 97,6 KB). Reescribir la Nota heredada (`memoria_peak_mb:sum_50`).
- **¿Se descarta con certeza?:** sí, por E4 y E7.

#### Caso AC1-003 · Ninguna solicitud pendiente fuera de alcance

- **Salud:** 92. `consultas_db` 86, `consultas_lectura` 86, `memoria_peak_mb` 45, `memoria_final_mb` 99. Con los ajustes: 99.
- **Resultado:** pasa en 28 commits, desde `8d11c4c`. De `09db5d1` a `0036d3b` fallaba porque el bloque quitado de la jornada no estaba en `bloques`: la jornada por semana llegó con `6531049` en `8d11c4c` (C-3).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** al tener menos PASSED, su objetivo de pico (560,4 KB) ya está después de la bajada de `8d11c4c`. La subida de 84,6 KB es casi toda `7770bef` (+75,1) y `758fc2d` (+9,2). La consulta de más es la de `7770bef`.
- **Observaciones de la prueba:** E1 muestra que una pendiente de sábado llega en `solicitudes` cuando hay otra posterior, pero la grilla es de lunes a viernes; si el validador la puede alcanzar en pantalla es comportamiento del navegador (ADR-G-13), y es el mismo estado anómalo de D-3. No se propone un caso nuevo.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90` y `memoria_peak_mb:sum_90` (84,3 de 84,6 KB). Reescribir la Nota heredada.
- **¿Se descarta con certeza?:** sí, por E4 y E7.

#### Caso AC1-004 · Acceso restringido al validador y al administrador

- **Salud:** 90. `memoria_peak_mb` 0, con el último valor de la corrida fallida. Sin ajuste.
- **Resultado:** pasa en 19 commits, de `2aa7fc9` a `5f55e1f`. De `124ae67` a `e61af05` fallaba con `302 == 200` (el administrador por rol llegó con US-08). Falla en `758fc2d` y `de79529` con `assert (200 == 200 and 404 == 200)`.
- **Veredicto:** Posible FP del resultado.
- **Por qué:** el fallo no es un defecto. `758fc2d` quitó `/solicitar/validacion/`, que era justamente la ruta duplicada de la Observación QA heredada (E6: `404`). El control de acceso sí se cumple en `/validador/`: el test falla en la primera aserción, la del validador en la segunda ruta. El pico de 958,3 KB es de esa corrida fallida; en las PASSED, `7770bef` lo había subido +247,5 KB (C-1).
- **Observaciones de la prueba:** la prueba quedó desactualizada: depende de una ruta que ya no existe (C-3, C-6).
- **Qué hacer:**
  - A.2: en el `.md` y en el `.py`, Ejecución: «Realizar `GET` a `/validador/` con cada cliente, y a `/configuracion/validacion/` como administrador.» Verificación: «El validador abre el panel (`200 OK`) y el administrador abre su pestaña Validación (`200 OK`).» y «El solicitante, el personal de apoyo, el cliente sin sesión y el administrador, que no tiene el rol de validador, son redirigidos con `302` a `/validacion/entrar/`.». Quitar `otra_ruta` del `.py`.
  - A.1: quitar la Etiqueta QA (Baja) y la Observación QA: el nombre de ruta duplicado ya no existe desde `758fc2d`.
  - A.4: en la Nota, quitar la frase sobre `/solicitar/validacion/` y dejar «El administrador entra a la validación por su propia pestaña (ADR-G-10).». Quitar la Nota `Ajuste de salud:` y sus cuatro ajustes: A.2 no se descuenta y el último valor es de una corrida fallida.
  - B: C-4.
- **¿Se descarta con certeza?:** sí. E6 muestra el `404` y `git show 758fc2d -- src/solicitudes/urls.py` muestra la línea quitada.

#### Caso AC1-005 · Robustez ante caracteres especiales o maliciosos

- **Salud:** 88. `consultas_db` 86, `consultas_lectura` 86, `memoria_peak_mb` 20, `memoria_final_mb` 92. Con los ajustes: 97.
- **Resultado:** pasa en 43 commits, desde `124ae67`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** su objetivo de pico es un mínimo especial (570,2 KB) que fija la bajada de `8d11c4c` (−26,8 KB). Desde ahí, además de `9d2b77c` (+14,0) y `7770bef` (+77,3), es el único test del panel en que la identidad visual de `e61af05` supera la tolerancia (+11,5 KB). Ese commit solo toca plantillas y estáticos, entre ellas `_base_validador.html`. Lo ajeno es 102,8 de 121,7 KB (84 %).
- **Observaciones de la prueba:** ninguna. Lee el HTML completo, que es lo que el criterio exige comprobar.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90` y `memoria_peak_mb:sum_80`. Reescribir la Nota heredada (`sum_50`), que no nombraba `e61af05` ni `9d2b77c`.
- **¿Se descarta con certeza?:** sí para las consultas y para `7770bef` (E4, E7). `e61af05` se atribuye por el contenido del commit (ningún `.py` fuera de las pruebas), sin una reproducción propia.

#### Caso AC1-006 · Panel en fin de semana con una pendiente de ese fin de semana

- **Salud:** 74. `consultas_db` 0, `consultas_lectura` 0, `memoria_final_mb` 39. Las tres comparan la corrida fallida con la única PASSED (C-4).
- **Resultado:** pasa solo en `78208b6`, cuando el panel leía un JSON (anacrónico, C-3). Falla en los 43 commits desde `124ae67` con «El panel responde 500 en fin de semana con una pendiente de ese día».
- **Veredicto:** Defecto real (D-3).
- **Por qué:** E1 reproduce el `500` fuera de pytest (`IndexError` en `solicitudes/validacion.py:61`) y precisa cuándo ocurre: sábado o domingo, y solo si todas las pendientes desde hoy son de ese fin de semana. Su salud de 74 no mide nada real: sale de 6 consultas de la corrida que termina en `500` contra las 4 del panel JSON de `78208b6`.
- **Observaciones de la prueba:** cubre el sábado con una pendiente del sábado. El domingo con una del domingo también cae (E1) y no lo cubre ningún caso; no hace falta otro, porque la causa y la corrección son las mismas.
- **Qué hacer:**
  - A.1 (D-3): la Observación QA (Media) sigue, con el primer guion y el impacto precisados como dice D-3.
  - B: C-4. Con la herramienta corregida, su salud sería 0.
- **¿Se descarta con certeza?:** no hay falso positivo que descartar: el defecto está confirmado por E1 y por el código.

### AC2: Solicitudes en competencia mostradas juntas

#### Caso AC2-001 · Dos o más solicitudes por el mismo bloque y fecha

- **Salud:** 90. `consultas_db` 86, `consultas_lectura` 86, `memoria_peak_mb` 35, `memoria_final_mb` 94. Con los ajustes: 99.
- **Resultado:** pasa en 38 commits, desde `09db5d1`; en `78208b6` fallaba con `KeyError: 'fecha'` (C-3).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** tiene los tres escalones de memoria ajenos: `9d2b77c` +10,3, `7770bef` +78,2 y `758fc2d` +8,4 KB, que son 96,9 de 98,4 KB (98 %). La consulta es la de `7770bef`.
- **Observaciones de la prueba:** el agrupamiento lo hace el test con los datos del servidor, porque el panel agrupa en el navegador (ADR-G-13, Aceptado).
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90` y `memoria_peak_mb:sum_90`. Reescribir la Nota heredada (`sum_50`).
- **¿Se descarta con certeza?:** sí, por E4 y E7.

#### Caso AC2-002 · Mismo bloque en fechas distintas

- **Salud:** 91. `consultas_db` 86, `consultas_lectura` 86, `memoria_peak_mb` 36. Con los ajustes: 99.
- **Resultado:** pasa en 38 commits, desde `09db5d1`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** es el único del panel con `memoria_final_mb` en 100. Su pico sube 95,6 KB y los saltos ajenos suman 96,4 KB (`9d2b77c` +10,1, `7770bef` +78,1, `758fc2d` +8,2), más que la subida, porque la bajada propia de `8d11c4c` (−20,1) es anterior.
- **Observaciones de la prueba:** como AC2-001 (ADR-G-13).
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90` y `memoria_peak_mb:sum_90`. Reescribir la Nota heredada.
- **¿Se descarta con certeza?:** sí, por E4 y E7.

#### Caso AC2-003 · Solicitudes de varios bloques que coinciden en uno

- **Salud:** 90. `consultas_db` 86, `consultas_lectura` 86, `memoria_peak_mb` 35, `memoria_final_mb` 97. Con los ajustes: 99.
- **Resultado:** pasa en 38 commits, desde `09db5d1`; en `78208b6` fallaba con `KeyError: 'bloque'`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** con dos solicitudes de varios bloques, su salto de `758fc2d` es el mayor del panel (+11,4 KB), junto con `9d2b77c` +9,8 y `7770bef` +78,0: 99,2 de 97,1 KB.
- **Observaciones de la prueba:** como AC2-001 (ADR-G-13).
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90` y `memoria_peak_mb:sum_90`. Reescribir la Nota heredada.
- **¿Se descarta con certeza?:** sí, por E4 y E7.

#### Caso AC2-004 · Orden por prioridad del área

- **Salud:** 90. `consultas_db` 86, `consultas_lectura` 86, `memoria_peak_mb` 32, `memoria_final_mb` 94. Con los ajustes: 99.
- **Resultado:** pasa en 43 commits, desde `124ae67`; en `78208b6` fallaba con `assert (4 == 1)`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** pasa desde antes que los demás de AC2, así que su objetivo incluye el +2 de `09db5d1`. La subida actual es la de C-1: +1 consulta de `7770bef` y 101,5 KB de pico ajenos (`9d2b77c` +11,7, `7770bef` +79,8, `758fc2d` +10,0) sobre una subida de 99,9.
- **Observaciones de la prueba:** ordena en el test, como el navegador (ADR-G-13); la prioridad es la del área (ADR-G-11, Aceptado).
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90` y `memoria_peak_mb:sum_90`. Reescribir la Nota heredada.
- **¿Se descarta con certeza?:** sí, por E4 y E7.

#### Caso AC2-005 · Solicitud sin competencia

- **Salud:** 90. `consultas_db` 86, `consultas_lectura` 86, `memoria_peak_mb` 34, `memoria_final_mb` 97. Con los ajustes: 99.
- **Resultado:** pasa en 38 commits, desde `09db5d1`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** con una sola pendiente, `758fc2d` no supera la tolerancia; quedan `9d2b77c` +11,7 y `7770bef` +78,3, que son 90,0 de 97,9 KB (92 %).
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90` y `memoria_peak_mb:sum_90`. Reescribir la Nota heredada.
- **¿Se descarta con certeza?:** sí, por E4 y E7.

### AC3: Una sola aprobación por bloque y fecha

#### Caso AC3-001 · Aprobación de una solicitud en competencia

- **Salud:** 97. `consultas_db` 87, `consultas_lectura` 85.
- **Resultado:** pasa en 43 commits, desde `124ae67`; en `78208b6`, `NoReverseMatch: resolver_solicitud` (C-3).
- **Veredicto:** Defecto real (R-2).
- **Por qué:** un `POST` de aprobación: +1 en `fe9d8f1` (15 → 16 consultas, 13 → 14 lecturas), que es la segunda consulta de grupos de `puede_validar` (E5).
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.1 (R-2): la Observación QA (Baja) sigue, con las líneas y el alcance al día (sección 5).
  - A.4: la Nota `Costo explicado:` sigue siendo cierta; agregar `consultas_db` +1 junto a `consultas_lectura` +1.
- **¿Se descarta con certeza?:** sí: E5 muestra la consulta repetida y que la corrección la quita.

#### Caso AC3-002 · Segunda aprobación del mismo bloque y fecha

- **Salud:** 96. `consultas_db` 80, `consultas_lectura` 80.
- **Resultado:** pasa en 43 commits, desde `124ae67`.
- **Veredicto:** Defecto real (R-2).
- **Por qué:** el `POST` se rechaza, pero `puede_validar` corre antes: +1 en `fe9d8f1` sobre un objetivo de 10. Con un objetivo bajo, la misma consulta pesa más (80).
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.1 (R-2): cubierto por la Observación QA de AC3-001.
  - A.4: Nota `Costo explicado:`, agregar `consultas_db` +1.
- **¿Se descarta con certeza?:** sí, por E5.

#### Caso AC3-003 · Aprobaciones simultáneas de dos validadores

- **Salud:** 96. `consultas_db` 81, `consultas_lectura` 79.
- **Resultado:** pasa en 38 commits, desde `09db5d1`; de `124ae67` a `9e699cd`, literal anterior del aviso (C-3).
- **Veredicto:** Defecto real (R-2).
- **Por qué:** dos `POST`, uno por validador: +2 en `fe9d8f1` (21 → 23 consultas, 19 → 21 lecturas).
- **Observaciones de la prueba:** simula la concurrencia en secuencia, con la pantalla de antes (ADR-G-12, Aceptado).
- **Qué hacer:**
  - A.1 (R-2): cubierto por la Observación QA de AC3-001.
  - A.4: Nota `Costo explicado:` (+2), agregar `consultas_db`.
- **¿Se descarta con certeza?:** sí, por E5.

#### Caso AC3-004 · Solicitud ya resuelta o retirada

- **Salud:** 93. `consultas_db` 67, `consultas_lectura` 67.
- **Resultado:** pasa en 38 commits, desde `09db5d1`; de `124ae67` a `9e699cd`, literal anterior (C-3).
- **Veredicto:** Defecto real (R-2).
- **Por qué:** intenta aprobar dos solicitudes ya cerradas: dos `POST`, +2 en `fe9d8f1` sobre un objetivo de 12. Es el puntaje más bajo de R-2 después de AC6-004.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.1 (R-2): cubierto por la Observación QA de AC3-001.
  - A.4: Nota `Costo explicado:` (+2), agregar `consultas_db`.
- **¿Se descarta con certeza?:** sí, por E5.

#### Caso AC3-005 · Bloque liberado por una cancelación

- **Salud:** 97. `consultas_db` 83, `consultas_lectura` 82.
- **Resultado:** pasa en 43 commits, desde `124ae67`.
- **Veredicto:** Defecto real (R-2).
- **Por qué:** un `POST` que aprueba B tras la cancelación: +1 en `fe9d8f1` (12 → 13 consultas, 11 → 12 lecturas).
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.1 (R-2): cubierto por la Observación QA de AC3-001.
  - A.4: Nota `Costo explicado:`, agregar `consultas_db`.
- **¿Se descarta con certeza?:** sí, por E5.

### AC4: Rechazo con motivo comunicado al solicitante

#### Caso AC4-001 · Rechazo con motivo

- **Salud:** 95. `consultas_db` 78, `consultas_lectura` 75.
- **Resultado:** pasa en 43 commits, desde `124ae67`.
- **Veredicto:** Defecto real (R-2).
- **Por qué:** un `POST` de rechazo: +1 en `fe9d8f1` sobre 9 consultas y 8 lecturas, el objetivo más bajo de AC4.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.1 (R-2): cubierto por la Observación QA de AC3-001.
  - A.4: Nota `Costo explicado:`, agregar `consultas_db`.
- **¿Se descarta con certeza?:** sí, por E5.

#### Caso AC4-002 · Rechazo sin motivo o con un motivo insuficiente

- **Salud:** 94. `consultas_db` 70, `consultas_lectura` 69.
- **Resultado:** pasa en 38 commits, desde `09db5d1`; de `124ae67` a `9e699cd`, el aviso anterior «Para rechaza…al encargado.» (C-3).
- **Veredicto:** Defecto real (R-2).
- **Por qué:** cinco `POST` (vacío, espacios, 7 y 9 caracteres, y 10 caracteres en la segunda): +5 en `fe9d8f1` (33 → 38, 32 → 37). Es el test donde R-2 suma más consultas.
- **Observaciones de la prueba:** ninguna. El largo mínimo es el de ADR-07-01 (`MINIMO_MOTIVO = 10`).
- **Qué hacer:**
  - A.1 (R-2): cubierto por la Observación QA de AC3-001.
  - A.4: la Nota `Costo explicado:` debe decir +5 en `consultas_db` y `consultas_lectura`.
- **¿Se descarta con certeza?:** sí, por E5.

#### Caso AC4-003 · Motivo comunicado al solicitante

- **Salud:** 98. `consultas_db` 90, `consultas_lectura` 89.
- **Resultado:** pasa en 43 commits, desde `124ae67`.
- **Veredicto:** Defecto real (R-2).
- **Por qué:** además del `POST`, lee `/solicitar/mis-solicitudes/` en la Ejecución, que cambió con otras historias antes del objetivo: `73fdaab` −1, `2865189` +1 y `da01bef` +2 (duplicadas de 1 a 2), ya absorbidos. Lo que baja es solo `fe9d8f1` +1 (20 → 21).
- **Observaciones de la prueba:** lee el historial del solicitante (US-09) porque el criterio pide que vea el motivo; la Nota lo dice.
- **Qué hacer:**
  - A.1 (R-2): cubierto por la Observación QA de AC3-001.
  - A.4: Nota `Costo explicado:`, agregar `consultas_db`.
- **¿Se descarta con certeza?:** sí, por E5 y la serie de 12.1.

#### Caso AC4-004 · Motivo dirigido solo al solicitante correspondiente

- **Salud:** 98. `consultas_db` 90, `consultas_lectura` 89.
- **Resultado:** pasa en 43 commits, desde `124ae67`.
- **Veredicto:** Defecto real (R-2).
- **Por qué:** rechaza la de `uno@uach.cl` y lee el historial de `dos@uach.cl`; tiene la misma serie que AC4-003 (−1, +1, +2 absorbidos) y el mismo +1 de `fe9d8f1`. El pico global de C-5 empieza aquí en `561bba1`, no en `72ac1e6`, y no mueve su salud.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.1 (R-2): cubierto por la Observación QA de AC3-001.
  - A.4: Nota `Costo explicado:`, agregar `consultas_db`.
- **¿Se descarta con certeza?:** sí, por E5.

#### Caso AC4-005 · Motivo de las solicitudes rechazadas al aprobar otra

- **Salud:** 97. `consultas_db` 85, `consultas_lectura` 83.
- **Resultado:** pasa en 38 commits, desde `09db5d1`; de `124ae67` a `9e699cd`, «Sus bloques … los obtiene.» (C-3).
- **Veredicto:** Defecto real (R-2).
- **Por qué:** dos `POST` (sin motivo y con motivo): +2 en `fe9d8f1` (27 → 29, 24 → 26).
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.1 (R-2): cubierto por la Observación QA de AC3-001.
  - A.4: Nota `Costo explicado:` (+2), agregar `consultas_db`.
- **¿Se descarta con certeza?:** sí, por E5.

### AC5: Registro de cada resolución

#### Caso AC5-001 · Registro de validador, hora y motivo

- **Salud:** 96. `consultas_db` 81, `consultas_lectura` 79.
- **Resultado:** pasa en 43 commits, desde `124ae67`.
- **Veredicto:** Defecto real (R-2).
- **Por qué:** aprueba una y rechaza otra: dos `POST`, +2 en `fe9d8f1` (21 → 23, 19 → 21).
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.1 (R-2): cubierto por la Observación QA de AC3-001.
  - A.4: Nota `Costo explicado:` (+2), agregar `consultas_db`.
- **¿Se descarta con certeza?:** sí, por E5.

#### Caso AC5-002 · Registro de los rechazos por competencia

- **Salud:** 97. `consultas_db` 87, `consultas_lectura` 85.
- **Resultado:** pasa en 38 commits, desde `09db5d1`; en `124ae67` a `9e699cd`, `AttributeError: 'Solicitud' object has no attribute 'asignada_a_id'` (C-3).
- **Veredicto:** Defecto real (R-2).
- **Por qué:** un solo `POST` que además rechaza a B: el rechazo en competencia no vuelve a pasar por `puede_validar`, así que es +1 (15 → 16, 13 → 14), no +2.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.1 (R-2): cubierto por la Observación QA de AC3-001.
  - A.4: Nota `Costo explicado:`, agregar `consultas_db`.
- **¿Se descarta con certeza?:** sí, por E5.

#### Caso AC5-003 · Resolución hecha por un administrador

- **Salud:** 100.
- **Resultado:** pasa en 13 commits, desde `fe9d8f1`. De `124ae67` a `9d2b77c` fallaba con `302 == 200`: hasta `2aa7fc9` porque no existía el administrador por rol (C-3), y de `2aa7fc9` a `9d2b77c` por un defecto real que `fe9d8f1` corrigió, como dice su Nota.
- **Veredicto:** Sano.
- **Por qué:** pasa solo desde el commit que trae R-2, así que no hay salto que medir. Además, para un administrador el `or` de `puede_validar` no evalúa el segundo rol, por el código. 13 PASSED bastan para asentar el objetivo.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada. La Nota heredada sobre el tramo `2aa7fc9`–`9d2b77c` sigue siendo cierta.
- **¿Se descarta con certeza?:** sí.

#### Caso AC5-004 · Inmutabilidad de la resolución

- **Salud:** 100.
- **Resultado:** pasa en 23 commits, desde `b706282`. De `09db5d1` a `b906a21` fallaba con `200 == 403`: una resuelta se podía borrar desde la administración, defecto real corregido en `b706282` (US-11), como dice su Nota.
- **Veredicto:** Sano.
- **Por qué:** tiene el +1 de R-2 en `fe9d8f1`, pero 13 de sus 23 PASSED son posteriores y la mediana lo absorbe. R-2 está en la Observación QA de AC3-001.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.4: la Nota `Costo explicado:` sigue siendo cierta; agregar `consultas_db` +1 y que la mediana ya lo absorbió. Sin ajuste.
- **¿Se descarta con certeza?:** sí.

#### Caso AC5-005 · Datos de resolución no falsificables

- **Salud:** 97. `consultas_db` 83, `consultas_lectura` 82.
- **Resultado:** pasa en 43 commits, desde `124ae67`.
- **Veredicto:** Defecto real (R-2).
- **Por qué:** un `POST` con `resuelta_por` y `resuelta_en` falsos: +1 en `fe9d8f1` (12 → 13, 11 → 12). Los campos extra no agregan consultas.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.1 (R-2): cubierto por la Observación QA de AC3-001.
  - A.4: Nota `Costo explicado:`, agregar `consultas_db`.
- **¿Se descarta con certeza?:** sí, por E5.

#### Caso AC5-006 · Consulta del registro

- **Salud:** 100.
- **Resultado:** pasa en 23 commits, desde `b706282`; antes, `NoReverseMatch: historial_validacion` (C-3).
- **Veredicto:** Sano.
- **Por qué:** sube +3 en `fe9d8f1`: +1 del `POST` y +2 del historial (`puede_validar` y `_envoltorio_validacion`); las duplicadas pasan de 0 a 1. La mediana lo absorbe (13 de 23 PASSED son posteriores). E5: la corrección de R-2 quita 1 en el `POST` y 1 en el historial; la segunda consulta del historial elige el envoltorio y la quitaría solo guardar los roles durante la petición.
- **Observaciones de la prueba:** lee la resolución en el historial de US-11. ADR-G-19 (Propuesto) decide si el registro de AC5 es ese historial o el panel; el caso no tiene la Nota `Depende de ADR`.
- **Qué hacer:**
  - A.4: agregar la Nota «Depende de ADR-G-19. Si se elige el panel de US-07, el caso verifica las resueltas del panel y deja el historial a US-11.». Precisar la Nota `Costo explicado:` (+3: +1 del `POST` y +2 del historial, de las que la corrección de R-2 quita 2).
  - A.5: ADR-G-19 dice que «US-11 no tiene documento de casos»; hoy existe `docs/tests/us-11-historial-de-solicitudes-validador.md` (`765ae75`, en esta rama). Actualizar el contexto y decidir.
- **¿Se descarta con certeza?:** sí para la salud. El oráculo depende de ADR-G-19.

### AC6: Ninguna solicitud aprobada sin validador

#### Caso AC6-001 · Solicitud nueva sin aprobación automática

- **Salud:** 65. `duracion_ejecucion` 63, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 69, `memoria_final_mb` 22. Duplicadas 17 (0 puntos, fuera de la salud). Con los ajustes: 89.
- **Resultado:** pasa en 43 commits, desde `124ae67`; en `78208b6`, `AttributeError: 'Solicitud' object has no attribute 'resuelta_por'`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** todo lo que subió es del asistente (C-2): 19 de 19 consultas (`d7a12ff` +8, `63c714a` +1, `7770bef` +4, `758fc2d` +6); 32,8 de 38,7 KB de pico (85 %); de la memoria final, solo `758fc2d` (+10,9 de +28,0 KB) supera la tolerancia (39 %). El tiempo sube 19 ms en tres saltos menores que 10 ms.
- **Observaciones de la prueba:** la acción bajo prueba es el envío de US-02; no se puede mover a Setup (C-2).
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90` (19 de 19), `memoria_peak_mb:sum_80` (32,8 de 38,7 KB) y `memoria_final_mb:sum_40` (10,9 de 28,0 KB). Reescribir la Nota heredada: tenía `memoria_final_mb:sum_70` y cifras de `d9c19fc` (+20 consultas, +213 KB, +50 KB). Agregar que el tiempo de Ejecución sube 19 ms por los mismos commits, sin ajuste, y que las 17 duplicadas son las de R-1 y R-2 de US-02.
- **¿Se descarta con certeza?:** sí para consultas y pico (E7 reproduce cada salto). La memoria final y el tiempo, solo en la parte que supera la tolerancia.

#### Caso AC6-002 · Aprobación forzada desde el envío

- **Salud:** 66. `duracion_ejecucion` 62, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 71, `memoria_final_mb` 29. Duplicadas 17. Con los ajustes: 90.
- **Resultado:** pasa en 44 commits, desde `78208b6`, uno antes que AC6-001.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** el mismo envío que AC6-001 con dos campos de estado de más, que el formulario ignora; las mismas 19 consultas ajenas. En memoria los saltos ajenos son algo mayores en proporción: 33,4 de 37,1 KB de pico (90 %) y `758fc2d` +11,8 de +26,3 KB de memoria final (45 %).
- **Observaciones de la prueba:** ninguna, además de la de AC6-001.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` (33,4 de 37,1 KB) y, nuevo, `memoria_final_mb:sum_40` (11,8 de 26,3 KB). Reescribir la Nota heredada (+12 consultas y +23 KB de `d9c19fc`) y agregar el tiempo y las duplicadas como en AC6-001.
- **¿Se descarta con certeza?:** igual que AC6-001.

#### Caso AC6-003 · Solicitud sin resolver al llegar su fecha

- **Salud:** 0 (ninguna PASSED).
- **Resultado:** no pasa en ningún commit. De `78208b6` a `8d11c4c`, `ImportError: recordar_confirmaciones` (C-3); desde `da01bef` (27 commits), «La solicitud vencida sigue pendiente».
- **Veredicto:** Defecto real (D-1).
- **Por qué:** falla siempre la misma aserción del oráculo desde que existe la tarea (sección 8 de qa-3): no es `sin_implementacion`. E3 lo reproduce en `de79529`.
- **Observaciones de la prueba:** supone que el vencimiento corre en `recordar_confirmaciones`; la Nota dice que se cambia el paso si va en otra tarea. El motivo automático no tiene texto literal todavía (ADR-07-03).
- **Qué hacer:**
  - A.1 (D-1): la Observación QA (Alta) sigue.
- **¿Se descarta con certeza?:** no hay falso positivo: el defecto está confirmado por E3 y por el código.

#### Caso AC6-004 · Aprobación por un rol no autorizado

- **Salud:** 87. `consultas_db` 33, `consultas_lectura` 33.
- **Resultado:** pasa en 43 commits, desde `124ae67`.
- **Veredicto:** Defecto real (R-2).
- **Por qué:** dos `POST` rechazados (solicitante y apoyo); para quien no es administrador ni validador, `puede_validar` hace las dos consultas de grupos. +2 en `fe9d8f1` sobre un objetivo de 6 (6 → 8): es el test donde R-2 pesa más (33). E5: 4 consultas por `POST`, 2 a `auth_group`.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.1 (R-2): cubierto por la Observación QA de AC3-001.
  - A.4: Nota `Costo explicado:` (+2), agregar `consultas_db`.
- **¿Se descarta con certeza?:** sí, por E5.

#### Caso AC6-005 · Aviso de la solicitud vencida

- **Salud:** 0 (ninguna PASSED).
- **Resultado:** no pasa en ningún commit. De `78208b6` a `8d11c4c`, `ImportError: recordar_confirmaciones` (C-3); desde `da01bef` (27 commits), «No se avisó la solicitud vencida».
- **Veredicto:** Defecto real (D-2).
- **Por qué:** misma aserción en todo el tramo posterior al anacronismo; E3 confirma 0 correos.
- **Observaciones de la prueba:** comprueba también que nadie más reciba el correo, como pide el criterio.
- **Qué hacer:**
  - A.1 (D-2): la Observación QA (Alta) sigue.
- **¿Se descarta con certeza?:** no hay falso positivo: el defecto está confirmado por E3 y por el código.

---

## 7. Salud global recalculada

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (sin correcciones, qa-2, 2.2) | 32 | 86 |
| Reproducción M1 | 32 | 85,75 (igual; el informe redondea) |
| Previsión tras el consumo: ajustes de C-1 en 9 tests y de C-2 en 2 (no hay `sin_implementacion` ni `posible_falso_positivo`) | 32 | 89,66 |
| Sin C-1 completo (los ajustes del panel en `sum_100`) | 32 | 89,91 |
| Sin C-2 completo (los ajustes de AC6-001 y AC6-002 en `sum_100`, con el tiempo) | 32 | 90,56 |
| Sin C-5 (los valores del pico global reemplazados por el commit anterior) | 32 | 90,56 |
| Sin C-4 (AC1-006 en 0, porque su resultado es un fallo persistente) | 32 | 88,25 |

| Test | Salud | Causa restante |
| --- | --- | --- |
| AC1-001, AC1-005 | 99 | `memoria_final_mb` 92: subida sin saltos sobre la tolerancia, sin causa demostrable |
| AC2-001, AC2-004 | 99 | `memoria_final_mb` 94: ídem |
| AC1-004 | 90 | `memoria_peak_mb` 0 de una corrida fallida de una prueba desactualizada (C-3, C-4); se mide de nuevo tras A.2 |
| AC1-006 | 0 | D-3 |
| AC3-001 a AC3-005, AC4-001 a AC4-005, AC5-001, AC5-002, AC5-005 | de 93 a 98 | R-2 |
| AC6-004 | 87 | R-2 |
| AC6-003 | 0 | D-1 |
| AC6-005 | 0 | D-2 |

**Lo que esto dice de la herramienta.**

- B: un test cuyo último commit falla se puntúa con las métricas de esa corrida fallida (C-4). AC1-006 queda en 74 aunque falla en los últimos 43 commits, y su objetivo sale de una sola PASSED anacrónica. Propuesta: salud 0 (o marca aparte) cuando el último commit no pasa, y marcar como no asentado un objetivo que sale de menos de 3 PASSED. Pendiente nuevo.
- B: evidencia para P-1. El pico global de C-5 (unos 1,8 MB en 24 tests, de `561bba1`/`72ac1e6` a `9d2b77c`) y los escalones de `9d2b77c` (+10 a +14 KB) y `7770bef` en los 9 tests del panel.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Destino | Prioridad |
| --- | --- | --- | --- | --- | --- |
| 1 | Implementar el vencimiento de las pendientes: rechazo automático con motivo, sin validador, fuera de la bandeja. Observación QA heredada con la reproducción de `de79529` | `us-07-panel-de-validacion.md`, AC6-003 (código: `solicitudes/services.py`) | D-1 | A.1 | Alta |
| 2 | Aviso por correo al solicitante de la solicitud vencida. Observación QA heredada | `us-07-panel-de-validacion.md`, AC6-005 | D-2 | A.1 | Alta |
| 3 | Precisar la Observación QA del `500` en fin de semana (cuándo ocurre y su impacto) | `us-07-panel-de-validacion.md`, AC1-006 | D-3 | A.1 | Media |
| 4 | Quitar `/solicitar/validacion/` del guion y del `.py` de AC1-004 | `us-07-panel-de-validacion.md` y `test_validacion_de_solicitudes.py`, AC1-004 | C-3 | A.2 | Alta |
| 5 | Quitar la Etiqueta y la Observación QA de AC1-004 (el defecto ya no está), la frase de la ruta duplicada y la Nota de ajuste | `us-07-panel-de-validacion.md`, AC1-004 | C-6 | A.1 | Baja |
| 6 | Ajustes y Notas nuevas del panel: `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` (`sum_80` en AC1-005) | AC1-001, AC1-002, AC1-003, AC1-005, AC2-001 a AC2-005 | C-1 | A.4 | Media |
| 7 | Ajustes y Notas nuevas del asistente: `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_80`/`sum_90`, `memoria_final_mb:sum_40` | AC6-001, AC6-002 | C-2 | A.4 | Media |
| 8 | Actualizar la Observación QA de R-2 (líneas 62 y 108, alcance de 16 tests y 14 con la salud baja) | `us-07-panel-de-validacion.md`, AC3-001 | R-2 | A.1 | Baja |
| 9 | Actualizar el commit de la Observación QA de R-1 a `de79529` | `us-07-panel-de-validacion.md`, AC1-001 | R-1 | A.1 | Baja |
| 10 | Agregar `consultas_db` a las 16 Notas `Costo explicado:` y corregir las cifras de AC4-002 (+5) y AC5-006 | AC3-001 a AC3-005, AC4-001 a AC4-005, AC5-001, AC5-002, AC5-004 a AC5-006, AC6-004 | C-6 | A.4 | Baja |
| 11 | Nota `Depende de ADR-G-19.` en AC5-006 | `us-07-panel-de-validacion.md`, AC5-006 | C-6 | A.4 | Baja |
| 12 | Actualizar el contexto de ADR-G-19 (US-11 ya tiene documento de casos) y decidirlo | `docs/adr/adr-general.md` | C-6 | A.5 | Media |
| 13 | Pendiente nuevo: salud de un test cuyo último commit falla, y objetivo de menos de 3 PASSED | `../qa-metricas/docs/pendientes-calculo-de-salud.md` | C-4 | B | Media |
| 14 | Evidencia de US-07 para P-1 (pico de C-5, escalones de `9d2b77c` y `7770bef`) | `../qa-metricas/docs/pendientes-calculo-de-salud.md`, P-1 | C-5 | B | Baja |

---

## 9. Referencias

**Ciclo QA.** `docs/tests/qa-3-escribir-el-informe-de-conclusiones.md` (secciones 6 a 13); `docs/tests/qa-2-medir-y-generar-el-informe.md` (2.2, 5.5 y 5.6); `docs/tests/qa-5-trabajo-entre-ciclos.md` (5.1, 5.3 y 5.4); `docs/tests/qa-1-escribir-casos-de-prueba.md` (6.3, 7.2, 7.3, 8.4 a 8.6); `docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`.

**Otros informes del ciclo.** `docs/tests/informe_us-02_de79529_conclusiones.md` (R-1 y R-2 del asistente); `docs/tests/informe_us-04_de79529_conclusiones.md` (C-1 y C-7).

**ADR.** `docs/adr/adr-us-07-*.md`: ADR-07-01 (largo mínimo del motivo), ADR-07-02 (rechazo de las solicitudes en competencia), ADR-07-03 (solicitud pendiente que nadie resuelve), los tres Aceptados. `docs/adr/adr-general.md`: ADR-G-04 (Aceptado), ADR-G-10, ADR-G-11 (Aceptado), ADR-G-12 (Aceptado), ADR-G-13 (Aceptado), ADR-G-19 (Propuesto).

**Commits de `main` citados.**

| Commit | PR | Descripción |
| --- | --- | --- |
| `e940d8f` | — | chore: initialize repository with module structure and contributor docs |
| `f6ba198` | #19 | feat/us-02-solicitud-reserva |
| `73fdaab` | #29 | feat/us-03-confirmar-asistencia |
| `78208b6` | #27 | feat/us-09-historial-solicitudes |
| `124ae67` | #28 | feat/us-07-validacion-real |
| `09db5d1` | #34 | feat/agenda-y-flotantes |
| `2865189` | #42 | feat/us-10-historial-sanciones |
| `0036d3b` | — | Primer borrador |
| `6531049` | (en #43) | feat(solicitudes): validator draws the bookable schedule of each date |
| `8d11c4c` | #43 | feat/jornada-por-semana |
| `da01bef` | #44 | feat/us-03-recordatorio |
| `b906a21` | #47 | docs/us-10-pendientes |
| `b706282` | #48 | feat/us-11-historial-validador |
| `e61af05` | #49 | refactor/identidad-visual |
| `72ac1e6` | #50 | feat/us-20-Modificar-el-formulario-de-check-out |
| `2aa7fc9` | #51 | feat/us-08-usuarios2 |
| `561bba1` | #53 | feat/us-12-historial-sanciones-admin |
| `d7a12ff` | #54 | feat/us-02-publicar-solicitantes |
| `0190b2b` | #55 | refactor/auditoria-interfaz |
| `725d165` | #56 | chore/limpieza-repo |
| `9d2b77c` | #57 | chore/produccion |
| `fe9d8f1` | #58 | feat/us-08-primer-administrador |
| `50acfac` | #59 | docs/redaccion-despliegue |
| `63c714a` | #60 | benrojasbarahona-auditoria-historia-10 |
| `eed76db` | #64 | docs/servidor-compartido |
| `7770bef` | #65 | feat/bloques-por-area |
| `d9c19fc` | #66 | fix/casos-prueba |
| `5f55e1f` | #68 | fix/defectos-qa-solicitud |
| `758fc2d` | #69 | feat/us-04-marcas-de-tope |
| `de79529` | #70 | docs/diagramas-al-dia-cierre |

Rama `fix/casos-prueba`: `765ae75` (test(solicitudes): implementar y documentar casos de us-11).

**Herramienta.** `../qa-metricas/src/domain.js` (`analyze`, `scoreMetric`, `toleranciaRuido`, `minimoEspecialDe`, `limiteCeroDe`, `puntajeEvolutivo`, `escalonPersistenteDe`, `aplicarAjusteSaludAPuntaje`); `../qa-metricas/config.json` (`PISO`, `TOLERANCIA_MIN`, `ESCALA_RELATIVA`, `MIN_ESPECIAL_PERSISTENCIA`, `DUP_OK`, `DUP_RISK`); `../qa-metricas/docs/pendientes-calculo-de-salud.md` (P-1).
