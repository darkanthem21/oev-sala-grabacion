# Auditoría QA de US-02: falsos positivos y fiabilidad del informe `50acfac`

| Campo | Valor |
| --- | --- |
| Historia | US-02 Solicitud de reserva |
| Informe auditado | `docs/tests/informe_us-02_50acfac.md` (salud global 72/100, 48 tests incluidos, 20 excluidos por `sin_passed`) |
| Datos | `docs/tests/1-us-02.csv`: 15.328 filas, 68 tests, 55 commits (primera línea de `main`, de `e940d8f` a `50acfac`) |
| Código bajo prueba | `main` en `50acfac`. La rama `fix/casos-prueba` solo cambia pruebas, `conftest.py` y documentación |
| Documentación de casos | `docs/tests/us-02-solicitud-de-reserva.md` (ahí quedan la Etiqueta QA y la Observación QA de cada caso, para el desarrollador) |
| Fecha | 2026-12-15 |

Este documento es para QA. Las observaciones del `.md` de la historia hablan solo de defectos reales del código y de cómo corregirlos. Aquí está el resto: qué parte del informe no se puede creer, por qué, cómo comprobarlo y cómo corregir la prueba o la herramienta.

---

## 1. Conclusiones

1. **`sin_passed` ocultaba nueve defectos reales.** AC3-001, AC3-006, AC3-010, AC6-003, AC7-002, AC7-004, AC9-006, AC10-004 y AC10-006 fallan siempre por la misma aserción, desde el primer commit en que la prueba se puede ejecutar hasta `50acfac`. Se cambiaron a `!sin_passed`. Destacan dos:
   - AC3-001: el campo de requerimientos no existe en la interfaz.
   - AC7-004: un `month=13` produce un 500, incluso en el calendario público, que no pide sesión.
2. **Los otros once `sin_passed` son funcionalidad sin implementar, no fallos.** AC4-007, AC7-003, AC8-001 a AC8-008 y AC10-007 están marcados `skip` ("Pendiente de implementación"), así que no tienen ninguna fila FAILED. Siguen como `sin_passed`. Tienen Observación QA porque son requisitos del enunciado que faltan:
   - Alta: AC4-007, AC7-003 y AC8-001.
   - Media: el resto.
3. **Consultas 0 y Lectura 0 en 40 de 48 tests.** Es la mayor causa de la salud 72 y es casi toda falso positivo o costo ajeno a US-02:
   - +1 por página por el aviso de reservas por confirmar (US-03, `da01bef`).
   - +1 por cada paso 1 por la nota del área (US-05, `29a9106`).
   - La revisión de vigencia en cada paso del asistente (`d7a12ff`). La exige AC3-011, así que es un costo necesario.
   - Todo eso sin ninguna tolerancia en las métricas de conteo (FP-1, FP-2).

   Lo que sí es real y de US-02 se resume en dos causas: R-1 y R-2 (sección 2). En el `.md` quedaron como Baja.
4. **El historial útil es corto.** El helper de pruebas `_bloque` usa `Bloque.fecha`, campo que llegó en `8d11c4c` (commit 38). Pasa lo siguiente:
   - Los commits 19–37 fallan con `FieldError`. US-02 entró en `f6ba198` (commit 16), así que ese tramo de su historia no está medido.
   - Casi todos los tests tienen solo 17 commits de referencia.
   - Cinco tests tienen 7 commits, porque solo pasan desde `d7a12ff`. Su 100 en Consultas es así por construcción (FP-5, FP-6).
5. **Memoria y duplicadas no sirven para priorizar.**
   - Memoria: 16 tests puntúan bajo 50 por saltos de 1 a 10 KB comunes a todo el proyecto (FP-3).
   - Duplicadas: se cuentan entre peticiones distintas. AC3-008 marca 159 duplicadas y las reales son 52; AC9-008 marca 97 y las reales son 22 (FP-4).
6. **Con `!sin_passed` la salud global baja de 72,1 a aproximadamente 60,7.** Los nueve tests entran con salud 0. Es lo esperado: ahora refleja los defectos.
7. **Hay tres pruebas en conflicto con el criterio que verifican.**
   - AC7-001 y AC9-007 esperan celdas de sábado y domingo. Se romperán cuando se corrija AC7-002.
   - AC7-002 y AC9-007 crean bloques con `dia=5`, un valor que el modelo rechaza.
   - El oráculo de faltantes de AC6-003 repite la redacción errónea del mensaje.

   Ver FP-8.

---

## 2. Criterios usados

- **Falso positivo (FP):** un hallazgo del informe (fallo, puntuación baja o métrica en rojo) que no corresponde a un defecto del código de US-02. Incluye artefactos del entorno de pruebas, de la metodología o de código de otras historias medido dentro del test.
- **Falso negativo (FN):** el informe o la prueba no muestran un problema que sí existe.
- **Riesgo de FP:**
  - Alto: la puntuación del test está dominada por un FP.
  - Medio: hay un hallazgo real, pero su severidad está exagerada.
  - Bajo: la puntuación se puede tomar tal cual.
- **¿Refleja la realidad?:** compara la salud asignada con lo que se observa al cruzar el CSV, el código de `main` y la historia git.

Abreviaturas de causas (detalle para el desarrollador en el `.md` de la historia):

- **R-1:** el envío del paso 3 revisa el mismo horario cuatro veces:
  - `solicitar` llama a `motivo_horario_invalido` antes de despachar el paso;
  - `guardar_solicitud_completa` la vuelve a llamar;
  - por cada bloque, `sol_bloque.full_clean()` ejecuta `clean()`;
  - y `SolicitudBloque.save()` vuelve a ejecutar `clean()`.

  La consulta de `Bloqueo` corre 4 veces por bloque. Desde `d7a12ff` son +8 a +18 consultas por envío, según los bloques. Prueba SQLite: un bloque, 36 consultas y 24 únicas; tres bloques, 60 y 34. Solo con quitar `full_clean()` bajan a 30 y 42.
- **R-2:** el paso 1 dibujado con un día elegido (un envío rechazado o la vuelta desde otro paso) recalcula los límites y la disponibilidad varias veces en la misma petición: `Parametros` ×4, plantilla semanal ×3 y cálculo del día ×2. Son 8 duplicadas reales de código de US-02 por cada dibujo.
- **X-1 (otras historias, solo para QA):** costos de otras historias que entran en los tests de US-02:
  - `sancion_vigente` se consulta dos veces por petición: `_sancionado` y `_aviso_sancion.html` (US-10, `2865189`). Es la única duplicada de los tests de una sola petición.
  - `_aviso_confirmar`: +1 por página (US-03, `da01bef`).
  - Nota del área: +1 por cada paso 1 (US-05, `29a9106`).
- **V-1:** la revisión de vigencia del horario en cada paso ≥ 2 y `area_del_asistente` (US-02, `d7a12ff`). Es un costo necesario de AC3-011 y no se informó al desarrollador como defecto. En los tests que hacen varios pasos explica la mayor parte del salto de `d7a12ff`. Ejemplos:
  - AC3-007: +24.
  - AC6-004: +12.
  - AC3-005: +16.

---

## 3. Matriz por test

La salud es la del mapa de calor del informe. "excluido" = `sin_passed` (no entra al promedio). Los saltos de consultas se miden entre el primer y el último commit con repeticiones PASSED.

| Caso | Salud | Riesgo FP | ¿Refleja la realidad? | Motivo | Etiqueta QA |
| --- | --- | --- | --- | --- | --- |
| AC1-001 | 80 | Alto | No, subestima | Consultas y Lectura 0 por 35 → 43: `da01bef` +2 y `29a9106` +1 (X-1), `d7a12ff` +5 (V-1). Las 15 duplicadas son de varias peticiones (FP-4). | Sano |
| AC1-002 | 71 | Alto | No, subestima | Consultas 7 → 9 por X-1 (`2865189` +2, `da01bef` +1), sin tolerancia (FP-1). Mem. 58/56 (FP-3). | Sano |
| AC1-003 | 100 | Bajo | Sí, por ventana | 48 → 56 por `da01bef` +8 (8 rutas con aviso, X-1). Aun así obtiene 100 porque la mediana de su ventana ya incluye el salto (FP-5). | Sano |
| AC1-004 | 80 | Alto | No, subestima | +1 en `da01bef`, `29a9106` y `d7a12ff` (X-1, V-1). | Sano |
| AC1-005 | 82 | Alto | No, subestima | Consultas planas en 36 commits. Mem. 9/10 por el salto global de `9d2b77c` (190,5 → 199,7 KB, FP-3). | Sano |
| AC3-001 | excluido | Ninguno desde `8d11c4c` | No: oculta un defecto | Commits 38–47: guion largo en `"Bloques: 08:10 – 09:40"` (FP-7). 48–54: "El formulario no ofrece un campo de requerimientos" (real). | Alta, `!sin_passed` |
| AC3-002 | 51 | Medio | Sí en dirección | +10 en `d7a12ff` (R-1, real). Ejecución 7 por +32 % (0,0349 → 0,0460 s), parte por R-1 y parte por el escalón de FP-9. Mem. 0/4 (FP-3). | Baja |
| AC3-003 | 42 | Medio | Sí en dirección | +18 en `d7a12ff` (R-1 con 3 bloques). Ejecución 0 y T. DB 15 coherentes con R-1. Mem. 0/0 (FP-3). | Baja |
| AC3-004 | 68 | Alto | Parcial | De +5 netos: 4 duplicadas reales (R-2); el resto es X-1 y el cambio de plantilla de `8d11c4c`. Mem. 40/41 (FP-3). | Baja |
| AC3-005 | 66 | Alto | No, subestima | 26 → 45: `da01bef` +3 (X-1) y `d7a12ff` +16 (V-1, revisión en cada envío del paso 2). Ejecución 14 por lo mismo. | Sano |
| AC3-006 | excluido | Ninguno desde `8d11c4c` | No: oculta un defecto | `assert 'Asegúrese… (tiene 501).' in []` en los 17 commits aplicables: el campo y su error no se dibujan. | Media, `!sin_passed` |
| AC3-007 | 63 | Alto | No, subestima | 41 → 71: `da01bef` +6 y `d7a12ff` +24, uno por cada uno de los 6 envíos (X-1, V-1). | Sano |
| AC3-008 | 78 | Medio | Parcial | De 159 duplicadas, 52 son de una misma petición (R-2: 8 por envío). +7 en `da01bef` y en `29a9106` (X-1). | Baja |
| AC3-009 | 80 | Medio | Parcial | +8 en `d7a12ff` (R-1). Solo verifica la prioridad expuesta (FN-4). | Baja |
| AC3-010 | excluido | Ninguno desde `8d11c4c` | No: oculta un defecto | 38–47: guion largo (FP-7). 48–54: "El resumen omite los requerimientos" (real). | Media, `!sin_passed` |
| AC3-011 | 100 | Medio | Sí, por ventana | Solo 7 commits de referencia (FP-5): 100 significa "no cambió desde `d7a12ff`". El costo de la revisión es necesario. | Sano |
| AC3-012 | 80 | Alto | No, subestima | +3 en `da01bef`, `29a9106` y `d7a12ff`: 3 pasos 1 dibujados (X-1, V-1). | Sano |
| AC4-001 | 83 | Alto | No, subestima | 20 consultas planas en 17 commits. Mem. 8/17 por el salto global (FP-3). | Sano |
| AC4-002 | 63 | Medio | Parcial | 72 → 94: `d7a12ff` +20 por R-1 en dos envíos y V-1; `da01bef` +2 (X-1). Ejecución 5. | Baja |
| AC4-003 | 72 | Alto | No, subestima | +3 en `2865189` y +1 en `da01bef` (X-1). Mem. 61/59 (FP-3). | Sano |
| AC4-004 | 49 | Alto | No, subestima | 36 → 44, todo X-1: `78208b6` −5, `2865189` +9 y `da01bef` +4 en 9 peticiones. Ejecución 1 y T. DB 0 por lo mismo, con FP-9. | Sano |
| AC4-005 | 80 | Alto | No, subestima | +2, +1, +1 (X-1, V-1). | Sano |
| AC4-006 | 79 | Alto | No, subestima | +2 (`da01bef`), +1 (`29a9106`), +5 (`d7a12ff`, V-1). | Sano |
| AC4-007 | excluido | — | Sí (no implementado) | `skip`: `Bloque` no tiene relación con `Area`. | Alta, `sin_passed` |
| AC4-008 | 81 | Alto | No, subestima | Mem. 0 con un rango de 745,5 a 752,6 KB: el último valor coincide con el máximo (FP-3). Ventana de 7 commits (FP-5). | Sano |
| AC5-001 | 52 | Medio | Sí en dirección | +8 en `d7a12ff` (R-1). T. DB 0 y Mem. 8/9 (+11 KB en `d7a12ff`, FP-3). Ejecución 100 pese a +40 %, por el escalón de FP-9. | Baja |
| AC5-002 | 63 | Medio | Sí en dirección | +8 en `d7a12ff` (R-1), +1 en `da01bef` (X-1). | Baja |
| AC5-003 | 80 | Medio | Parcial | +8 en `d7a12ff` (R-1), +2 en `da01bef` (X-1). | Baja |
| AC5-004 | 42 | Medio | Parcial | +10 en `d7a12ff` (R-1, dos bloques). Mem. 2/5 (FP-3). | Baja |
| AC5-005 | 80 | Medio | Parcial | +10 en `d7a12ff` (R-1), +5 de X-1. Las 36 duplicadas incluyen el reenvío que hace la propia prueba (FP-4). | Baja |
| AC5-006 | 98 | Medio | Sobreestima levemente | 11 duplicadas reales (R-2) que no puntúan, porque las duplicadas no cuentan en la salud. Ventana de 7 commits (FP-5). | Baja |
| AC6-001 | 42 | Medio | Parcial | +12 en `d7a12ff` (R-1 y V-1). Mem. 7/4 (FP-3). | Baja |
| AC6-002 | 42 | Medio | Parcial | +12 en `d7a12ff` (R-1 y V-1). Mem. 2/2 (FP-3). | Baja |
| AC6-003 | excluido | Ninguno desde `8d11c4c` | No: oculta un defecto | Mensaje "faltan los datos de 0 acompañante(s)" cuando sobra uno, en los 17 commits aplicables. | Media, `!sin_passed` |
| AC6-004 | 65 | Alto | No, subestima | 23 → 38: `da01bef` +3 y `d7a12ff` +12 en los envíos del paso 2 (X-1, V-1). | Sano |
| AC6-005 | 65 | Alto | No, subestima | Igual que AC6-004. | Sano |
| AC6-006 | 72 | Medio | Parcial | +20 en `d7a12ff` (R-1 y V-1), +2 en `da01bef`. | Baja |
| AC6-007 | 80 | Medio | Sí en dirección | +8 en `d7a12ff` (R-1). | Baja |
| AC6-008 | 72 | Medio | Parcial | +12 en `d7a12ff` (R-1 y V-1), +2 en `da01bef`. | Baja |
| AC7-001 | 70 | Alto | No, subestima | +1 en cada commit de otra historia (X-1, `8d11c4c`). Mem. 50/47 (FP-3). El oráculo choca con AC7 (FP-8). | Sano |
| AC7-002 | excluido | Ninguno desde `8d11c4c` | No: oculta un defecto | Commits 38–49: `'LUN'…'SÁB'`; 50–54: `'Lun'…'Sáb'`. Siempre 7 columnas. | Media, `!sin_passed` |
| AC7-003 | excluido | — | Sí (no implementado) | `skip`: los bloques no dependen del área. | Alta, `sin_passed` |
| AC7-004 | excluido | Ninguno desde commit 19 | No: oculta un defecto | 500 con `month=13` en los 36 commits aplicables. | Media, `!sin_passed` |
| AC7-005 | 84 | Alto | No, subestima | Mem. 27/10 por FP-3, con 7 consultas planas. Ventana de 7 commits. | Sano |
| AC7-006 | 70 | Alto | No, subestima | Igual que AC7-001 (X-1). | Sano |
| AC8-001 | excluido | — | Sí (no implementado) | `skip`: AC8 completo sin implementar. | Alta, `sin_passed` |
| AC8-002 a AC8-008 | excluido | — | Sí (no implementado) | `skip`, dependen de AC8-001. | Media, `sin_passed` |
| AC9-001 | 100 | Medio | Sí, por ventana | Ventana de 7 commits (FP-5). | Sano |
| AC9-002 | 80 | Alto | No, subestima | +1 en `da01bef`, `29a9106` y `d7a12ff`. | Sano |
| AC9-003 | 80 | Alto | No, subestima | +2 en `da01bef`, `29a9106` y `d7a12ff`. | Sano |
| AC9-004 | 74 | Alto | No, subestima | +2, +2, +3 (X-1, V-1). Mem. 74/70 (FP-3). | Sano |
| AC9-005 | 52 | Alto | No, subestima | 43 → 52, todo X-1 y `8d11c4c`. Ejecución 17 por lo mismo. Mem. 31/40 (FP-3). Aserciones condicionales (FN-5). | Sano |
| AC9-006 | excluido | Ninguno desde `8d11c4c` | No: oculta un defecto | El día sigue seleccionable en los 17 commits aplicables. | Baja, `!sin_passed` |
| AC9-007 | 80 | Alto | No, subestima | +2, +2, +3 (X-1, V-1). Usa `dia=5`, un valor inválido (FP-8). | Sano |
| AC9-008 | 80 | Medio | Parcial | De 97 duplicadas, 22 son reales (R-2). +5 en `da01bef` y `29a9106`, +15 en `d7a12ff`. | Baja |
| AC10-001 | 80 | Alto | No, subestima | 7 → 12: +1 en `da01bef` (X-1) y +4 en `d7a12ff` (V-1). 1 duplicada (sanción, X-1). | Sano |
| AC10-002 | 79 | Alto | No, subestima | Igual que AC10-001. | Sano |
| AC10-003 | 52 | Medio | Sí en dirección | +8 en `d7a12ff` (R-1). Mem. 8/9 (FP-3). | Baja |
| AC10-004 | excluido | Ninguno desde `8d11c4c` | No: oculta un defecto | `AssertionError: '0'`: se registra con `acepta_terminos=0`. | Media, `!sin_passed` |
| AC10-005 | 79 | Alto | No, subestima | Igual que AC10-001. | Sano |
| AC10-006 | excluido | Ninguno desde `8d11c4c` | No: oculta un defecto | Con términos vacíos se muestra la casilla y se registra. | Media, `!sin_passed` |
| AC10-007 | excluido | — | Sí (no implementado) | `skip`: no se guarda la aceptación. | Media, `sin_passed` |

Total: 68 casos (AC8-002 a AC8-008 van agrupados en una fila). Etiquetas: 4 Alta, 15 Media, 20 Baja y 29 Sano.

---

## 4. Falsos positivos y riesgos de la metodología

### FP-1. Las métricas de conteo no tienen tolerancia

- **Qué pasa:** Consultas, Lectura y Escritura comparan contra la mediana sin margen. +1 consulta sobre 7 lleva la métrica a 0.
- **Tests afectados:** 40 de 48 tienen Consultas 0 y Lectura 0.
- **Evidencia:**
  - AC1-002: 7 → 9 consultas por dos commits de otras historias, y puntúa 0.
  - AC10-001: +1 por el aviso de US-03 y +4 por la revisión de vigencia, y puntúa 0.
- **Cómo solucionarlo:** en la herramienta, aplicar una tolerancia relativa mínima (por ejemplo 5 % de la referencia, o 1–2 unidades) a las métricas de conteo. Es la misma recomendación de la auditoría de US-01.

### FP-2. Costos de otras historias y costos necesarios medidos como regresión de US-02

- **Qué pasa:** el asistente dibuja en cada página los avisos de otras historias (X-1), y US-02 agregó en `d7a12ff` una revisión necesaria (V-1). Ambos entran en `fases.ejecucion()`.
- **Evidencia (consultas por commit, de la serie del CSV):**

  | Commit | Historia | Efecto típico |
  | --- | --- | --- |
  | `78208b6` | US-09 | −1 a −9 (paso 1 más barato) |
  | `2865189` | US-10 | +2 a +9 (sanción consultada 2 veces por petición) |
  | `8d11c4c` | jornada por semana | +1 a +3 en el calendario |
  | `da01bef` | US-03 | +1 por página dibujada (`_aviso_confirmar`) y ~+7,5 % de tiempo |
  | `29a9106` | US-05 | +1 por cada paso 1 dibujado (nota del área) |
  | `d7a12ff` | US-02 | V-1 en cada paso ≥ 2, más R-1 en el paso 3; ~+10,8 % de tiempo |

  Ejemplos:
  - AC4-004 (salud 49) sube 36 → 44 sin ninguna línea de US-02 involucrada.
  - AC9-005 (salud 52) sube 43 → 52, también todo de X-1.
- **Cómo comprobarlo:** con el script de la sección 7.1, listar los saltos por commit. Si un salto cae en un commit que no toca `solicitudes/`, es X-1.
- **Cómo solucionarlo:**
  - En la herramienta, permitir fijar el objetivo manual en "Ajustes de gráficos" después de un merge de otra historia, documentando el motivo.
  - Para US-10, sugerir al equipo de esa historia leer `sancion_vigente` una sola vez por petición (por ejemplo, pasarlo al contexto). Es la única duplicada de los tests de una petición, como AC10-001 y AC10-002.
  - V-1 no se reporta al desarrollador. Si se quisiera reducir, se podría revisar la vigencia solo al entrar al paso 3 y al enviar. Pero eso es una decisión de diseño, no un defecto.

### FP-3. La memoria se penaliza por saltos globales de 1 a 10 KB

- **Qué pasa:** la memoria se mide en una sola repetición por commit, y su tolerancia (≈ 2σ de los saltos) queda casi en 0. Si el último valor coincide con el máximo histórico, la puntuación es 0.
- **Tests afectados:** 16 con memoria bajo 50: AC1-005, AC10-003, AC3-002, AC3-003, AC3-004, AC4-001, AC4-004, AC4-008, AC5-001, AC5-004, AC6-001, AC6-002, AC7-001, AC7-005, AC7-006 y AC9-005.
- **Evidencia:**
  - AC4-008: valores entre 745,5 y 752,6 KB en 7 commits. El último es 752,6 (el máximo) y puntúa 0 por +1 KB.
  - AC1-005: 190,5 → 199,7 KB en `9d2b77c` (commit 52), un commit que no toca US-02. El mismo salto aparece en casi todos los tests.
  - AC5-001: +11 KB en `d7a12ff`. Este sí es de US-02, pero es +3 % y corresponde a V-1.
- **Cómo solucionarlo:** usar `max(2σ, 5 % de la referencia)`, medir al menos 2 repeticiones y no usar filas copiadas para la memoria (FP-10).

### FP-4. Las duplicadas se cuentan entre peticiones distintas

- **Qué pasa:** `consultas_duplicadas = total − SQL únicos` sobre todo el bloque de ejecución. Las consultas de sesión, usuario y parámetros de cada envío cuentan como repetidas.
- **Evidencia (medido con la prueba SQLite, separando por petición):**

  | Test | Duplicadas del informe | Duplicadas dentro de una petición | Desglose por petición |
  | --- | --- | --- | --- |
  | AC3-008 | 159 | 52 | 8, 8, 8, 8, 8, 4, 8 (R-2) |
  | AC9-008 | 97 | 22 | 7, 3, 3, 8, 1 (R-2) |
  | AC3-004 | 9 | 4 | R-2 |
  | AC10-001 | 1 | 1 | sanción (X-1) |
- **Efecto:** las duplicadas no cuentan en la salud (`domain.js`), pero aparecen en el "top 10" del informe y pueden priorizar mal.
- **Cómo solucionarlo:** calcular las duplicadas por petición en `conftest.py` (cortar en `request_started` y `request_finished`), igual que lo propuesto para US-01.

### FP-5. Ventanas de referencia de 17 y 7 commits

- **Qué pasa:** la mediana usa solo los commits PASSED de cada test.
  - La mayoría pasa desde `8d11c4c` (commit 38), con 17 commits de referencia.
  - AC3-011, AC4-008, AC5-006, AC7-005 y AC9-001 pasan desde `d7a12ff` (commit 48), con 7 commits.
  - AC1-002, AC1-005, AC3-004, AC4-003, AC4-004, AC7-001, AC7-006 y AC9-005 pasan desde el 19, con 36 commits.
- **Efecto:**
  - Un test con 7 commits posteriores a todos los merges relevantes tiene Consultas 100 por construcción. Por eso AC3-011 y AC9-001 tienen salud 100 y AC5-006 tiene 98: no significa que sean más eficientes que el resto.
  - Un test con 36 commits arrastra X-1 completo.
  - El mismo costo puntúa distinto según dónde empieza la ventana. AC1-003 tiene +8 en `da01bef` y saca 100, porque su mediana ya incluye el salto.
- **Cómo solucionarlo:** comparar los tests de una historia en una ventana común (por ejemplo, desde el commit en que pasa la mayoría), o usar como referencia los últimos N commits.

### FP-6. Anacronismo: el helper `_bloque` usa un campo posterior

- **Qué pasa:** las pruebas actuales se aplican a commits donde el modelo era distinto:
  - Commits 0–18: `ImportError` y errores de colección (la app de solicitudes aún no existía o no era importable).
  - Commits 19–37: `FieldError: Cannot resolve keyword 'fecha'` o `Bloque() got unexpected keyword 'fecha'`. `_bloque` filtra con `fecha__isnull`, y el campo `Bloque.fecha` llegó en `8d11c4c` (commit 38).
- **Efecto:**
  - No afecta la salud, pero US-02 (mergeada en `f6ba198`, commit 16) queda sin historial medido en sus primeros 22 commits. Los efectos de US-17, US-09 y US-10 sobre el asistente no se ven.
  - Retrasa el "Primer commit PASSED" de casi todos los tests.
  - Alimenta `sin_passed` en los nueve defectos. Por eso, para decidir `!sin_passed`, se contaron solo los commits aplicables, desde 38 (o desde 19 en AC7-004).
- **Cómo solucionarlo:**
  - En la herramienta, clasificar como "no aplica" los fallos por `ImportError`, `FieldError`, `TypeError` de constructor de modelo o error de colección.
  - Opcional en la prueba: que `_bloque` busque por `dia` e `inicio` sin `fecha__isnull` cuando el campo no exista. No se recomienda: complica la prueba por un beneficio solo histórico.

### FP-7. Fallos por cambio de requisito o de formato (commits 38–47)

- **Qué pasa:** antes de `d7a12ff`, varios textos y rutas tenían otro formato, y la prueba actual espera el nuevo:
  - el resumen usaba guion largo, `"Bloques: 08:10 – 09:40"` (afecta a AC3-001 y AC3-010);
  - mensajes con otra redacción;
  - redirecciones sin `&paso=1`;
  - funcionalidades que llegaron en ese commit: la vigencia (AC3-011), la información de la unidad (AC4-008), la solicitud repetida (AC5-006), el panel del día (AC7-005) y el enlace del día (AC9-001).
- **Efecto:** no son defectos de entonces. En AC3-001 y AC3-010 el tramo 38–47 falla por formato, y desde 48 falla por el defecto real. Ambos tramos fallan, así que la decisión `!sin_passed` no cambia.
- **Cómo solucionarlo:** solo documentar. Para decidir `sin_passed` o `!sin_passed`, mirar el mensaje del último tramo (sección 7.2).

### FP-8. Pruebas en conflicto con el criterio o con el modelo

- **AC7-001:**
  - Exige que la grilla tenga todos los días del mes (`calendar.monthrange`), sábados y domingos incluidos.
  - Cuando se corrija AC7-002 (calendario de lunes a viernes), fallará.
  - **Corrección:** esperar solo los días con `weekday() < 5`. Actualizar el guion de Verificación en el `.md` y el comentario del código con el mismo texto.
- **AC9-007 y AC7-002:**
  - Crean `Bloque.objects.create(dia=5, …, fecha=sabado)`. El modelo rechaza ese valor: con `clean_fields()` da "Valor 5 no es una opción válida.", porque `Dia` solo tiene de lunes a viernes. `objects.create` salta la validación, así que la prueba construye un estado que no se puede crear desde la administración.
  - En AC9-007, además, se espera que el sábado sea seleccionable, lo que contradice AC7.
  - **Corrección:**
    - En AC9-007, usar una fecha hábil sin jornada: desactivar la plantilla de ese día, agregar el bloque puntual y verificar que vuelve a ser seleccionable.
    - En AC7-002, verificar sin crear bloques de sábado (solo que no hay columnas de fin de semana). Si se quiere probar que un bloque de sábado no se ofrece, usar `full_clean()` para mostrar que no es creable.
- **AC6-003:**
  - El oráculo del caso con faltantes espera `"…faltan los datos de 2 acompañante(s); tienes 1 completo(s)."` para 3 personas y 1 acompañante. Falta 1, no 2: la prueba codifica el mismo error de `revisar_acompanantes` que se reportó al desarrollador.
  - **Corrección:** cuando se corrija el mensaje, cambiar el texto esperado a la nueva redacción, en el `.md` y en el código.
- **Riesgo:** sin estos ajustes, la corrección de AC7-002 y AC6-003 producirá dos o tres fallos nuevos que parecerán regresiones.

### FP-9. La tolerancia de tiempo es absoluta y tiene un escalón

- **Qué pasa:** el tiempo usa `PISO` = 0,01 s. Dentro de la tolerancia la puntuación es 100; justo fuera se calcula desde el objetivo y cae de golpe.
- **Evidencia:**
  - AC5-001 sube 40 % (0,0240 → 0,0337 s). La diferencia con la mediana queda bajo 0,01 s y obtiene Ejecución 100.
  - AC3-002 sube 32 % (0,0349 → 0,0460 s), queda poco más de 0,01 s sobre la mediana y obtiene 7.
- **Cómo solucionarlo:** tolerancia relativa (`max(PISO, k % de la referencia)`) y descontar desde `objetivo + tolerancia`.

### FP-10. Muestras copiadas (riesgo bajo)

- **Qué pasa:** cuando `qa_deps.py` decide que no cambió el código del que depende un test, una de las 3 repeticiones se copia del commit anterior.
- **Efecto:** en tiempo solo puede suavizar una regresión. En memoria, con una sola repetición medida, la mediana mezcla valores de dos commits.
- **Cómo solucionarlo:** excluir las filas copiadas de la memoria, o marcarlas y dejarlas fuera de la mediana.

### FP-11. Las fechas del informe son de ejecución, no de commit (cosmético)

"Evolución por commit" y "Primer commit PASSED" muestran `fecha_ejecucion`. La corrección es la misma que en US-01: `git show -s --format=%ci <hash>`.

### FP-12. El informe generado competía con el `.md` de la historia (corregido)

- **Qué pasa:** `informe_us-02_50acfac.md` tiene los encabezados que `inspectMdFormat` usa para reconocer un `.md` de historia, así que podía quedar asociado a US-02 en lugar de `us-02-solicitud-de-reserva.md`.
- **Estado:** corregido en `qa-metricas/features/project-route/project-route.js`. `buildProjectStories` ahora prefiere el `.md` con más casos documentados. Verificado: la historia tiene 68 casos, el informe 0. Este documento evita esos encabezados a propósito.

### FP-13. Numeración de criterios con hueco (cosmético)

La historia salta de AC1 a AC3: no hay AC2. El informe dice "Criterios de aceptación: 9", que es correcto, pero quien lea la matriz puede creer que falta un criterio. Conviene confirmar con el autor de la historia si AC2 se eliminó o se fusionó, y dejarlo anotado.

---

## 5. Falsos negativos

### FN-1. `sin_passed` ocultaba nueve defectos reales

Para cada caso se descartó el tramo anacrónico (FP-6) y se revisó el mensaje del tramo aplicable. En todos falla la misma aserción del oráculo hasta `50acfac`.

| Caso | Aplicable desde | Mensaje en el último tramo | Causa en `main` | Prioridad |
| --- | --- | --- | --- | --- |
| AC3-001 | 38 | "El formulario no ofrece un campo de requerimientos" | `solicitar.html` paso 2 no dibuja `observaciones` (lo quitó `e3fbfeb`, incluido en `f6ba198`) | Alta |
| AC3-006 | 38 | `'Asegúrese… (tiene 501).' in []` | Mismo origen: el error del campo no se muestra | Media |
| AC3-010 | 38 | "El resumen omite los requerimientos" | La ficha del paso 3 no usa `reserva.observaciones` | Media |
| AC6-003 | 38 | "faltan los datos de 0 acompañante(s)" | `revisar_acompanantes` usa `esperados` en lugar de la diferencia | Media |
| AC7-002 | 38 | Columnas `Lun…Sáb`, `Dom` | `AgendaCalendar` hereda de `HTMLCalendar` y dibuja 7 días | Media |
| AC7-004 | 19 | 500 con `month=13` | `construir_calendario_contexto`: el `try` solo cubre `int()`; `monthrange` y `date` fallan fuera de rango | Media |
| AC9-006 | 38 | El día sigue seleccionable | `obtener_dias_con_disponibilidad` no considera los bloques ya pedidos por el usuario | Baja |
| AC10-004 | 38 | `AssertionError: '0'` | `bool(request.POST.get("acepta_terminos"))` acepta `"0"` y `"false"` | Media |
| AC10-006 | 38 | Se muestra la casilla | Con `Parametros.terminos` vacío no se bloquea el envío | Media |

Comprobaciones hechas fuera de pytest (SQLite en memoria, sin tocar el CSV):

- `/solicitar/calendario/` sin sesión responde 500 con `month=13`, `month=0`, `year=0` y `year=99999`.
- `forms.BooleanField` rechaza `"0"` y `"false"` y acepta `"1"` y `"on"`. Es la corrección propuesta para AC10-004.

**Procedimiento para los próximos `sin_passed`:**

1. Revisar los mensajes por commit (sección 7.2).
2. Descartar el tramo con `ImportError`, `FieldError`, `TypeError` del constructor del modelo o errores de colección.
3. Si desde ahí hasta HEAD falla siempre la misma aserción del oráculo (aunque cambie el formato intermedio, FP-7), es un defecto: `!sin_passed` y Observación QA.
4. Si el test está marcado `skip` y no tiene filas FAILED, dejar `sin_passed`. No usar la etiqueta Omitido: la herramienta agrega `@pytest.mark.skip` al código.

### FN-2. El doble envío concurrente no está cubierto

AC5-005 prueba el reenvío secuencial (el asistente se limpia al guardar). `guardar_solicitud_completa` no bloquea filas ni tiene una restricción única. Dos POST simultáneos del paso 3, desde dos pestañas o con un doble clic antes de la respuesta, pasan ambos la revisión y registran dos solicitudes.

- **Cómo comprobarlo:** `TransactionTestCase` con dos hilos que envían el paso 3 a la vez con la misma sesión.
- **Sugerencia:** si el equipo lo considera requisito, agregar un caso a AC5. Como no hay prueba que falle, no se informó al desarrollador.

### FN-3. AC7-004 no cubre el calendario público

La prueba solo pide `/solicitar/?year=2027&month=13`. `/solicitar/calendario/` comparte `construir_calendario_contexto`, no pide sesión y también responde 500. Conviene agregar esa ruta a la Ejecución de AC7-004, manteniendo el texto 1 a 1 en el `.md` y en el código. La observación al desarrollador ya lo menciona.

### FN-4. Coberturas parciales

- **AC3-009:** verifica la prioridad que expone la solicitud, no que el orden de atención la respete. Si la prioridad se calcula bien pero la bandeja ordena por fecha, la prueba sigue pasando.
- **Filas de acompañante ocultas:** las filas que oculta `x-show` se siguen enviando. Ningún caso las cubre: un usuario que llena dos filas y luego baja la cantidad recibe el error de AC6-003. Se informó al desarrollador como causa probable dentro de AC6-003.

### FN-5. Pruebas que dependen de la fecha

- **AC9-002 y AC9-005:** tienen aserciones condicionales, que solo verifican si cierta fecha cae dentro del mes mostrado. Según el día en que se ejecuten, verifican menos.
- **Corte semanal:** las pruebas que calculan la primera fecha pedible con `_fecha_base()` pueden cambiar de semana si se ejecutan cerca del corte. Ninguna fila del CSV muestra ese fallo, pero el riesgo existe.
- **Cómo solucionarlo:** fijar la fecha con un reloj controlado (`freezegun` o un parámetro de `obtener_limites_reserva`) y quitar las condiciones.

---

## 6. Cambios aplicados al `.md` de la historia

- Los 68 casos de `docs/tests/us-02-solicitud-de-reserva.md` tienen ahora `6. **Etiqueta QA (Prioridad):**` y `7. **Observación QA (Comentario):**`, en el orden y formato que escribe la herramienta (antes de `8. **Etiquetas:**` o de `#### Notas:`).
- Distribución: 4 Alta, 15 Media, 20 Baja y 29 Sano.
- Pasan de `sin_passed` a `!sin_passed`: AC3-001, AC3-006, AC3-010, AC6-003, AC7-002, AC7-004, AC9-006, AC10-004 y AC10-006.
- Siguen como `sin_passed` (no implementados, con observación): AC4-007, AC7-003, AC8-001 a AC8-008 y AC10-007.
- Las 20 observaciones Baja describen R-1 (15 casos) o R-2 (AC3-004, AC3-008, AC5-006 y AC9-008), con las consultas exactas de cada test y el ahorro esperado. AC9-006 también es Baja, por ser un defecto de usabilidad sin riesgo de datos.
- Las 29 observaciones Sano dicen "Sin hallazgos en el código" y, cuando el informe muestra una baja, aclaran que viene de otras historias o de la revisión de vigencia. El desarrollador no tiene que investigarla.
- Se verificó con el propio `parseMd` de la herramienta (`src/domain.js`):
  - se leen los 68 casos;
  - ninguno queda sin observación;
  - Setup, Teardown y Notas siguen intactos;
  - y se reconocen los 9 `!sin_passed`.
- Al cargar el CSV con este `.md`, la salud global baja de 72,1 a aproximadamente 60,7.
- Cuando se corrija R-1, conviene regenerar el CSV con `--reemplazar` y revisar que las consultas del paso 3 bajen. Ejemplos con un bloque:
  - AC5-001: de 36 a unas 26.
  - AC3-003: de 87 a unas 63.

---

## 7. Cómo verificar

> Ejecutar `pytest` agrega filas a `docs/tests/1-us-02.csv`, porque `pytest_sessionfinish` escribe siempre ahí. Antes de comprobar algo con pytest, respaldar el CSV o restaurarlo después. Las pruebas de 7.3 no pasan por pytest y no tocan el CSV.

### 7.1. Saltos de consultas por commit de un test (FP-1, FP-2, FP-5)

```sh
python3 - "$1" <<'EOF'
import csv, statistics as st, sys
from collections import OrderedDict, defaultdict
pref = sys.argv[1] if len(sys.argv) > 1 else "test_ac4_004"
filas = list(csv.DictReader(open("docs/tests/1-us-02.csv", encoding="utf-8")))
commits = list(OrderedDict((f["git_version"][:7], 1) for f in filas))
por = defaultdict(list)
for f in filas:
    if f["nombre_caso_prueba"].startswith(pref) and f["resultado_final"] == "PASSED":
        por[f["git_version"][:7]].append(f)
previo = None
for i, c in enumerate(commits):
    fs = por.get(c)
    if not fs:
        continue
    q = st.median(int(f["consultas_db"]) for f in fs)
    t = min(float(f["duracion_ejecucion"]) for f in fs)
    mem = [f["memoria_peak_mb"] for f in fs if f["memoria_peak_mb"]]
    marca = "" if previo is None or q == previo else f"  <-- {q - previo:+g}"
    print(i, c, "q", q, "t", round(t, 4), "mem", mem, marca)
    previo = q
EOF
```

Cruzar cada salto con `git log --oneline -1 <hash>`. Si el commit no toca `src/solicitudes/`, es X-1.

### 7.2. Mensajes de error por commit (para decidir `sin_passed` o `!sin_passed`)

```sh
python3 - <<'EOF'
import csv
from collections import Counter, OrderedDict
test = "test_ac3_001"
filas = [f for f in csv.DictReader(open("docs/tests/1-us-02.csv", encoding="utf-8"))
         if f["nombre_caso_prueba"].startswith(test)]
previo = None
for i, c in enumerate(OrderedDict((f["git_version"][:7], 1) for f in filas)):
    msj = Counter((f["resultado_final"], f["mensaje_error"][:100]) for f in filas if f["git_version"][:7] == c)
    if msj != previo:
        print(i, c, dict(msj))
    previo = msj
EOF
```

En los nueve `!sin_passed` debe verse el tramo 0–18 (importación), el 19–37 (`FieldError` de `fecha`) y desde 38 el mensaje del oráculo. En AC3-001 y AC3-010, el mensaje cambia en 48 (FP-7).

### 7.3. Contar consultas por petición sin pytest (R-1, R-2, FP-4)

Script independiente con SQLite en memoria. No escribe en el CSV. Guardarlo fuera del repositorio (por ejemplo en `/tmp/qa_sql.py`) y ejecutarlo desde la raíz del proyecto con el Python del entorno virtual:

```python
import os, sys
sys.path.insert(0, "src")
os.environ["DB_ENGINE"] = "sqlite3"
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "oev.settings")
import django; django.setup()
from django.conf import settings
settings.ALLOWED_HOSTS = ["*"]
from django.core.management import call_command
call_command("migrate", verbosity=0)

from collections import Counter
from django.db import connection
from django.test import Client
from django.test.utils import CaptureQueriesContext

def medir(client, metodo, url, data=None):
    with CaptureQueriesContext(connection) as ctx:
        getattr(client, metodo)(url, data or {})
    sql = [q["sql"] for q in ctx.captured_queries]
    rep = {s[:90]: n for s, n in Counter(sql).items() if n > 1}
    print(metodo.upper(), url, "total", len(sql), "únicas", len(set(sql)), "repetidas", rep)

# Crear área, solicitante y bloque con los mismos helpers del conftest de solicitudes,
# iniciar sesión con client.force_login(usuario), recorrer los pasos 1 y 2,
# y medir el POST del paso 3 con medir(client, "post", "/solicitar/?paso=3", {...}).
```

Valores de referencia en `50acfac`:

- POST del paso 3 con 1 bloque: 36 consultas, 24 únicas. Con 3 bloques: 60 y 34. La consulta de `Bloqueo` aparece 4 veces por bloque (R-1).
- GET del paso 3: 12 consultas; GET del paso 2: 11. La única duplicada es la sanción (X-1).
- POST del paso 1 con un bloque inexistente: 26 consultas y 9 duplicadas: `Parametros` ×4, plantilla ×3, cálculo del día ×2 y sanción ×2 (R-2 y X-1).
- `GET /solicitar/calendario/?month=13` sin sesión, con `DEBUG=0`: 500 (AC7-004, FN-3).

### 7.4. Comprobar `dia=5` (FP-8)

```python
from datetime import time
from agenda.models import Bloque
Bloque(dia=5, inicio=time(10), termino=time(11, 30)).clean_fields()
# ValidationError: {'dia': ['Valor 5 no es una opción válida.']}
```

### 7.5. Que la herramienta lea bien el `.md` de la historia

En la herramienta, abrir el proyecto y revisar que US-02 queda asociada a `us-02-solicitud-de-reserva.md` (68 casos) y no a `informe_us-02_50acfac.md` ni a este documento. En la tabla de casos deben aparecer las 68 etiquetas QA y los 9 `!sin_passed`.
