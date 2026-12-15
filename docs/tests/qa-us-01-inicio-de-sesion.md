# Auditoría QA de US-01: falsos positivos y fiabilidad del informe `50acfac`

| Campo | Valor |
| --- | --- |
| Historia | US-01 Inicio de sesión |
| Informe auditado | `docs/tests/informe_us-01_50acfac.md` (salud global 85/100, 40 tests incluidos, 3 excluidos por `sin_passed`) |
| Datos | `docs/tests/1-us-01.csv`: 10.003 filas, 43 tests, 55 commits (primera línea de `main`, de `e940d8f` a `50acfac`) |
| Código bajo prueba | `main` en `50acfac`. La rama `fix/casos-prueba` solo cambia pruebas, `conftest.py` y documentación |
| Documentación de casos | `docs/tests/us-01-inicio-de-sesion.md` (ahí quedan la Etiqueta QA y la Observación QA de cada caso, para el desarrollador) |
| Fecha | 2026-12-14 |

Este documento es para QA. Las observaciones del `.md` de la historia hablan solo de defectos reales del código. Aquí está todo lo demás: qué parte del informe no se puede creer, por qué, cómo comprobarlo y cómo corregir la prueba o la herramienta.

---

## 1. Conclusiones

1. **Tres defectos reales quedaban ocultos por `sin_passed`.** AC1-003, AC2-004 y AC5-009 fallan por la misma aserción desde que existe la funcionalidad hasta `50acfac`. No son pruebas rotas: el código está mal. Se cambió su etiqueta a `!sin_passed`. AC5-009 es crítico: el bloqueo de AC5 se evade con espacios en el correo.
2. **Una sola causa explica todas las subidas de consultas en `2aa7fc9`.** Desde ese commit (US-08), `Usuario.save()` abre siempre `transaction.atomic()`. En pruebas eso agrega `SAVEPOINT`/`RELEASE` por cada guardado del usuario. El aumento es de exactamente +2 consultas por guardado en los 27 tests afectados, sin cambiar lecturas ni escrituras (salvo +1 lectura `FOR UPDATE` en AC4-007 y AC6-008). Es un costo real pero pequeño. Como las métricas de conteo no tienen tolerancia, la herramienta lo puntúa con 0.
3. **Memoria y duplicadas tienen alto riesgo de falso positivo.** Hay 9 tests de AC4/AC5 con memoria entre 0 y 9 puntos por un crecimiento de 1 a 7 % acumulado en todo el proyecto. Las duplicadas cuentan como repetidas las consultas de peticiones HTTP idénticas que la propia prueba envía en bucle.
4. **AC3-001, AC3-002, AC3-004 y AC3-006 miden el panel del solicitante, no el login.** El tiempo y las consultas que los hunden (salud 57 y 58 en AC3-001 y AC3-006) los aportan US-02, US-03, US-05, US-09, US-10 y US-17 en `/solicitar/`. El POST de ingreso se mantiene estable en todo el historial.
5. **Con `!sin_passed` la salud global baja.** Los tres tests entran al promedio con salud 0 (sin repeticiones PASSED, todas sus métricas valen 0). La salud global pasa de 85 a aproximadamente 79. Es lo esperado: ahora refleja los defectos.

---

## 2. Criterios usados

- **Falso positivo (FP):** un hallazgo del informe (fallo, puntuación baja o métrica en rojo) que no corresponde a un defecto del código de US-01. Incluye artefactos del entorno de pruebas, de la metodología o de código de otras historias medido dentro del test.
- **Falso negativo (FN):** el informe o la prueba no muestran un problema que sí existe.
- **Riesgo de FP:**
  - Alto: la puntuación del test está dominada por un FP.
  - Medio: hay un hallazgo real, pero su severidad está exagerada.
  - Bajo: la puntuación se puede tomar tal cual.
- **¿Refleja la realidad?:** compara la salud asignada con lo que se observa al cruzar el CSV, el código de `main` y la historia git.

Abreviaturas de causas reales (detalle en el `.md` de la historia):

- **R-A:** `Usuario.save()` siempre transaccional desde `2aa7fc9`. Suma +2 consultas por guardado.
- **R-B:** `Parametros.cargar()` se ejecuta dos veces por intento fallido. Es 1 duplicada real por petición.
- **R-C:** un fallo de ingreso sobre una cuenta desactivada ejecuta `SELECT … FOR UPDATE` sobre los administradores activos.

---

## 3. Matriz por test

| Caso | Salud | Riesgo FP | ¿Refleja la realidad? | Motivo | Etiqueta QA |
| --- | --- | --- | --- | --- | --- |
| AC1-001 | 100 | Bajo | Sí | Estable desde `45106e9`. Los fallos de los commits 13–29 eran FP-8 (botón sin `type`). | Sano |
| AC1-002 | 100 | Bajo | Sí en métricas | La cobertura real es menor que la declarada (FN-3). Fallos 13–29 = FP-8. | Sano |
| AC1-003 | excluido | Ninguno desde `73fdaab` | No: la exclusión oculta un defecto | Commits 9–21: `mis_solicitudes` no existía. 22–23: la vista aún no soportaba `next`. 24–54: defecto real (`RedirectView` sin `query_string=True`). | Media, `!sin_passed` |
| AC1-004 | 95 | Bajo | Casi | Consultas 100 esconde R-A por la ventana de referencia (FN-2, FP-6). Mem. 73 es ruido (FP-3). La duplicada 1 es R-B. | Baja |
| AC2-001 | 100 | Bajo | Sí | — | Sano |
| AC2-002 | 100 | Bajo | Sí | — | Sano |
| AC2-003 | 84 | Medio | Parcial | Consultas 0 por R-A ×3 sin tolerancia (FP-1). Mem. 68/68 (FP-3). | Baja |
| AC2-004 | excluido | Ninguno desde `283a6c6` | No: oculta un defecto | `assert 'get' == 'post'` en los 42 commits aplicables. | Alta, `!sin_passed` |
| AC3-001 | 57 | Alto | No, sobreestima | Ejecución 6, Lectura 0 y Mem. 35/25 vienen del `GET /solicitar/` (FP-4). De +13 consultas, solo +2 son del login (R-A). | Baja |
| AC3-002 | 78 | Alto | No, sobreestima | Consultas y Lectura 0 por tres vistas del solicitante (FP-4), más R-A. | Baja |
| AC3-003 | 85 | Medio | Parcial | R-A ×4 (FP-1). Mem. 74/78 (FP-3). | Baja |
| AC3-004 | 89 | Medio | Parcial | De +5 consultas: +3 de `/solicitar/mis-solicitudes/` (US-10, US-03; FP-4) y +2 de R-A. | Baja |
| AC3-005 | 86 | Medio | Parcial | R-A ×4 (FP-1). Mem. 77/78 (FP-3). | Baja |
| AC3-006 | 58 | Alto | No, sobreestima | Ejecución 16, Lectura 14 y Mem. 26/27 por `/solicitar/` (FP-4). R-A ×2. | Baja |
| AC3-007 | 85 | Medio | Parcial | R-A ×3 (FP-1). Mem. 77/77 (FP-3). | Baja |
| AC4-001 | 85 | Medio | Parcial | R-A ×1 (FP-1). Mem. 76/76 (FP-3). Escritura incluye un INSERT artificial (FP-7). | Baja |
| AC4-002 | 84 | Medio | Parcial | R-A ×3. Mem. 69/68 (FP-3). FP-7. | Baja |
| AC4-003 | 94 | Medio | Subestima (debería rondar 100) | Mem. 72/72 (FP-3). Las consultas no cambian en todo el historial. | Sano |
| AC4-004 | 85 | Medio | Parcial | R-A ×1. Mem. 76/71 (FP-3). FP-7. Oráculo frágil (FP-10). | Baja |
| AC4-005 | 85 | Medio | Parcial | R-A ×1. Mem. 71/74 (FP-3). FP-7. | Baja |
| AC4-006 | 80 | Alto | No, subestima | Mem. 0/0 por +22 KB (+5 %) en 33 commits (FP-3). Código sano. | Sano |
| AC4-007 | 73 | Medio | Sí en dirección | Lectura 0 es real (R-C). Consultas 0 exagera R-A + R-C (FP-1). Mem. FP-3. | Baja |
| AC4-008 | 81 | Medio | Parcial | R-A ×5. Mem. 56/53 (FP-3). Duplicadas 22 infladas (FP-2). | Baja |
| AC4-009 | 84 | Medio | Parcial | R-A ×3. Mem. 71/73 (FP-3). | Baja |
| AC5-001 | 70 | Alto | Parcial | R-A ×5 real. Mem. 0/0 (FP-3). Duplicadas 20, de las cuales 5 son reales (FP-2). | Baja |
| AC5-002 | 70 | Alto | Parcial | R-A ×6. Mem. 2/2 (FP-3). Duplicadas 15 (FP-2). | Baja |
| AC5-003 | 95 | Bajo | Subestima levemente | Mem. 77/77 (FP-3). | Sano |
| AC5-004 | 83 | Alto | No, subestima | Mem. 0/25 (FP-3). Consultas estables y sin escrituras. | Sano |
| AC5-005 | 88 | Medio | Parcial | R-A ×2 (FP-1). Mem. 80/100. | Baja |
| AC5-006 | 70 | Alto | Parcial | R-A ×11. Mem. 0/0 (FP-3). Duplicadas 37 (FP-2). | Baja |
| AC5-007 | 71 | Alto | Parcial | R-A ×6. Mem. 4/4 (FP-3). Duplicadas 17 (FP-2). | Baja |
| AC5-008 | 70 | Alto | Parcial | R-A ×5. Mem. 2/2 (FP-3). Duplicadas 20 (FP-2). | Baja |
| AC5-009 | excluido | Ninguno desde `283a6c6` | No: oculta un defecto crítico | `assert False` en `bloqueado_tras_variantes` en los 42 commits aplicables. | Crítica, `!sin_passed` |
| AC5-010 | 71 | Alto | Parcial | R-A ×5. Mem. 4/4 (FP-3). Duplicadas 36 (FP-2). Oráculo frágil (FP-10). | Baja |
| AC5-011 | 71 | Alto | Parcial | R-A ×5. Mem. 9/3 (FP-3). | Baja |
| AC6-001 | 100 | Bajo | Sí | — | Sano |
| AC6-002 | 100 | Bajo | Sí | Los fallos 9–12 son anacronismo (FP-9): el enlace "Volver" apuntaba a `/login/`, la puerta vigente antes de `283a6c6`. | Sano |
| AC6-003 | 100 | Bajo | Sí | — | Sano |
| AC6-004 | 100 | Bajo | Sí | — | Sano |
| AC6-005 | 99 | Bajo | Sí | — | Sano |
| AC6-006 | 90 | Medio | Parcial | R-A ×4 (FP-1). FP-7. | Baja |
| AC6-007 | 95 | Bajo | Sí en dirección | Consultas 50 por R-A ×1. | Baja |
| AC6-008 | 80 | Bajo | Sí en dirección | Lectura 0 es real (R-C). R-A ×5. | Baja |

---

## 4. Falsos positivos y riesgos de la metodología

### FP-1. Los `SAVEPOINT` cuentan como consultas, y las métricas de conteo no tienen tolerancia

- **Qué pasa:** `pytest-django` envuelve cada test en una transacción. Cualquier `transaction.atomic()` del código abre entonces un `SAVEPOINT` y un `RELEASE SAVEPOINT`, y `conftest.py` los suma a `consultas_db`. En producción esas sentencias son un `BEGIN`/`COMMIT`, que tampoco se miden igual. Además, "Las métricas de conteo no tienen tolerancia": +2 consultas sobre una mediana de 8 ya llevan la métrica a 0.
- **Tests afectados:** los 27 marcados como Baja.
- **Evidencia:** en `2aa7fc9` las "otras" consultas (`consultas_db − consultas_lectura − consultas_escritura`) suben exactamente 2 por cada guardado del usuario:

  | Test | Guardados en ejecución | Consultas antes → después |
  | --- | --- | --- |
  | AC4-001 | 1 | 8 → 10 |
  | AC3-005 | 4 | 60 → 68 |
  | AC5-001 | 5 | 29 → 39 |
  | AC5-006 | 11 | 66 → 88 |

  Los tests sin guardados (AC4-003, AC4-006, AC5-003, AC5-004, AC6-003/004/005) no cambian.
- **Cómo comprobarlo:**
  - Sin ejecutar nada, con el CSV:

    ```sh
    python3 - <<'EOF'
    import csv
    for r in csv.DictReader(open("docs/tests/1-us-01.csv", encoding="utf-8")):
        if r["nombre_caso_prueba"].startswith("test_ac4_001") and r["resultado_final"] == "PASSED":
            otras = int(r["consultas_db"]) - int(r["consultas_lectura"]) - int(r["consultas_escritura"])
            print(r["git_version"][:7], otras)
    EOF
    ```

    Pasa de 2 a 4 en `2aa7fc9`.
  - Para ver el SQL, con el test temporal de la sección 7.1. Debe imprimir `['SAVEPOINT', 'UPDATE', 'RELEASE']`.
- **Cómo solucionarlo:**
  - En `src/conftest.py`, excluir de `consultas_db` las sentencias `SAVEPOINT`, `RELEASE SAVEPOINT` y `ROLLBACK TO SAVEPOINT`. No conviene una columna nueva, porque la herramienta exige 19 columnas.
  - En la herramienta, dar a las métricas de conteo una tolerancia relativa mínima (por ejemplo 5 % de la referencia) o al menos 1 o 2 unidades.
  - El costo real de R-A queda en el `.md` como Baja para el desarrollador.

### FP-2. Las consultas duplicadas se cuentan entre peticiones distintas

- **Qué pasa:** `consultas_duplicadas = total − SQL únicos` sobre todo el bloque de ejecución. Un test que envía 5 POST idénticos genera la misma consulta de sesión, de usuario y de parámetros en cada uno, y todas cuentan como "N+1".
- **Tests afectados:** el top 10 de duplicadas completo (AC5-006 37, AC5-010 36, AC4-008 22, AC5-001 20, AC5-008 20, AC5-007 17, AC5-002 15, AC3-002 14, AC5-011 14, AC3-005 12).
- **Evidencia (AC5-001):** 20 duplicadas = 5 (SELECT de la vista, 6 veces) + 5 (SELECT de `authenticate`, 6 veces) + 10 (`Parametros`, 11 veces). Solo 5 son duplicadas dentro de una misma petición: el doble `Parametros.cargar()` (R-B) de los intentos 1 a 5. Los tests con un único POST fallido (AC1-004, AC4-001) marcan exactamente 1 duplicada, que es R-B.
- **Cómo comprobarlo:** dividir las consultas del test por petición. En el test temporal, conectar `django.core.signals.request_started` y cortar la lista de `connection.queries_log` en cada señal.
- **Cómo solucionarlo:** en `conftest.py`, calcular las duplicadas por petición (sumar `len(q) − len(set(q))` de cada tramo entre `request_started` y `request_finished`). Si no, documentar en la sección de metodología que la métrica incluye la repetición propia del test, y no usarla para priorizar.

### FP-3. La memoria se penaliza por un crecimiento global del proyecto

- **Qué pasa:** la memoria se mide en una sola repetición por commit (`QA_MEMORIA=1`). Su tolerancia se estima con la σ de los saltos entre commits, que son de 0 a 1 KB, así que la tolerancia queda casi en 0. El `PISO` de 0,1 MB solo actúa como techo, nunca como mínimo. Un crecimiento de 2 a 7 % repartido en decenas de commits termina con el último valor igual al máximo histórico, y la puntuación es 0.
- **Tests afectados:** con puntuación de memoria bajo 10: AC4-006, AC5-001, AC5-002, AC5-004, AC5-006, AC5-007, AC5-008, AC5-010 y AC5-011. Con puntuación entre 26 y 80: casi todo el resto de AC3, AC4 y AC5.
- **Evidencia:** el salto mediano de memoria por commit es el mismo en todos los tests a la vez (+4 KB en `73fdaab`, +3 KB en `0036d3b`, +4 KB en `48375c8`, +4 KB en `9d2b77c`). Eso indica crecimiento del proyecto (más rutas, modelos y configuración cargados por petición), no de US-01. Ejemplos:
  - AC4-006: 0,435 → 0,457 MB (+5 %), sin cambiar ninguna consulta.
  - AC5-001: 0,453 → 0,484 MB (+7 %).
- **Cómo comprobarlo:** en el CSV, para cada test, restar `memoria_peak_mb` entre commits consecutivos (filas PASSED no copiadas) y comparar la mediana del salto entre tests en un mismo commit. Si todos suben juntos, es global.
- **Cómo solucionarlo:**
  - En la herramienta, usar para la memoria una tolerancia mínima relativa (por ejemplo `max(2σ, 5 % de la referencia)`) o tratar `PISO` como mínimo además de techo.
  - Medir memoria en al menos 2 repeticiones.
  - Opcional: una métrica de referencia (un test "vacío" que solo hace un GET) para restar el crecimiento base del proyecto.

### FP-4. Los tests de AC3 miden vistas de otras historias

- **Qué pasa:** AC3-001, AC3-002, AC3-004 y AC3-006 hacen `GET` a `/solicitar/`, `/solicitar/mis-solicitudes/` o `/solicitar/mis-sanciones/` dentro de `fases.ejecucion()`. Ese costo crece con funcionalidades de otras historias.
- **Evidencia (consultas de AC3-001 por commit):**

  | Consultas | Commit | Historia |
  | --- | --- | --- |
  | 22 → 27 | `f6ba198` | US-02 |
  | +3 | `dc057b4` | US-17 |
  | −3 | `78208b6` | US-09 |
  | +2 | `2865189` | US-10 |
  | +1 | `8d11c4c` | jornada por semana |
  | +1 | `da01bef` | US-03 |
  | +1 | `29a9106` | US-05 |
  | +2 | `2aa7fc9` | R-A, US-08 |
  | +1 | `d7a12ff` | US-02 |

  En el mismo periodo, los tests que solo hacen el POST de ingreso tienen tiempos planos:
  - AC3-005 (4 ingresos): 0,0426 → 0,0429 s.
  - AC4-009: 0,0263 → 0,0268 s.

  En cambio, AC3-001 pasa de 0,0387 a 0,0575 s y AC3-006 de 0,0679 a 0,078 s.
- **Cómo comprobarlo:** comparar la serie de AC3-001 con la de AC3-005 (sección 7.2). Si las consultas de AC3-001 suben en commits que no tocan `personas/`, el costo es del panel.
- **Cómo solucionarlo:**
  - Opción A: dejar en `fases.ejecucion()` solo el POST de ingreso y mover el `GET` del panel a `fases.verificacion()`, que no cuenta consultas. Hay que mantener la trazabilidad 1 a 1: actualizar el guion en Ejecución/Verificación del `.md` y el comentario del código.
  - Opción B: mantener el diseño y fijar en "Ajustes de gráficos" un objetivo manual, explicando que el panel pertenece a US-02.
  - En cualquier caso, revisar este crecimiento en la auditoría de US-02.

### FP-5. La tolerancia de tiempo es absoluta y tiene un escalón

- **Qué pasa:** el tiempo usa `PISO` = 0,01 s fijo. Para un test de 0,09 s eso es 11 %; para uno de 0,011 s es 90 %. Además, dentro de la tolerancia la puntuación es 100, y justo fuera se calcula linealmente desde el objetivo, así que puede caer de golpe a casi 0.
- **Evidencia:**
  - AC3-002 sube 25 % (0,0733 → 0,0919 s; mediana 0,0867) y obtiene Ejecución 100.
  - AC3-001 sube 25 % (mediana 0,0458 → 0,0575 s, 0,0117 sobre el objetivo) y obtiene 6.
- **Cómo solucionarlo:** usar una tolerancia relativa (`max(PISO, k % de la referencia)`) y empezar a descontar desde `objetivo + tolerancia`, no desde el objetivo.

### FP-6. La referencia depende de cuándo empezó a pasar cada test

- **Qué pasa:** la mediana se calcula sobre los commits PASSED de cada test. El mismo cambio de código puntúa distinto según dónde empieza la ventana.
- **Evidencia:** R-A suma +2 consultas en AC1-004 y en AC4-001 desde `2aa7fc9`.
  - AC1-004 pasa desde `48375c8` (commit 41). La mayoría de su historial ya tiene 10 consultas, así que la mediana es 10 y la puntuación es 100.
  - AC4-001 pasa desde el commit 21. Su mediana es 8, así que la puntuación es 0.
- **Cómo solucionarlo:** comparar los tests de una historia en una ventana común (por ejemplo, desde el primer commit en que pasa la mayoría), o usar como referencia los últimos N commits.

### FP-7. La fila de `Parametros` se crea dentro de la ejecución

- **Qué pasa:** `Parametros.cargar()` es un `get_or_create(pk=1)`. En los tests que no lo llaman en Setup, el primer intento fallido crea la fila dentro de la ejecución: un SELECT fallido, un INSERT y SAVEPOINT/RELEASE. En producción la fila ya existe.
- **Tests afectados:** AC1-004, AC2-003, AC4-001 a AC4-009, AC5-003, AC6-006 y AC6-008. Los de AC5 (salvo AC5-003) ya llaman `Parametros.cargar()` en Setup.
- **Evidencia:** AC4-001 tiene 2 escrituras: el INSERT de `Parametros` y el UPDATE del usuario. AC5-001, que carga en Setup, tiene 5 escrituras para 5 fallos, una por fallo.
- **Efecto:** el valor es constante, así que hoy no cambia la puntuación. Sí distorsiona los valores absolutos de Escritura y Consultas, y cambiaría la puntuación si alguien agrega la fila por migración.
- **Cómo solucionarlo:** agregar en Setup el guion "Parámetros del sistema con valores por defecto (`intentos_maximos=5`, `minutos_bloqueo=15`)." con `Parametros.cargar()`, igual que en AC5, manteniendo el texto 1 a 1 en el `.md` y en el código.

### FP-8. Fallos históricos por un oráculo más estricto que HTML (AC1-001, AC1-002)

- **Qué pasa:** entre `283a6c6` y `528b490` (commits 13–29) ambos fallan con `assert 0 == 1`. Buscan un botón con `type="submit"` explícito, pero el `<button>` sin `type` ya era de envío por defecto. `45106e9` agregó `type="submit"` para satisfacer la prueba.
- **Inconsistencia:** AC6-002 acepta el valor por defecto (`b["attrs"].get("type", "submit")`).
- **Efecto:** no afecta la salud (solo cuentan las repeticiones PASSED). Sí retrasa el "Primer commit PASSED" y, en otros casos, puede producir un `sin_passed` falso.
- **Cómo solucionarlo:** decidir un solo criterio para la historia. Lo recomendable es aceptar el valor por defecto de HTML en AC1-001 y AC1-002, como AC6-002.

### FP-9. Fallos por anacronismo

- **Qué pasa:** la herramienta aplica las pruebas actuales a commits donde la funcionalidad no existía. Los fallos de ese tramo no son defectos:
  - Commits 0–3: `ImportError: No module named 'oev.settings'` y errores de colección.
  - Commits 4–8: errores de colección.
  - Commits 9–12: `NoReverseMatch: 'login_solicitante'`.
  - Commits 9–21: `NoReverseMatch: 'mis_solicitudes'` en AC1-003.
  - Commits 13–20: 11 tests (AC4-001 a AC4-007, AC4-009, AC5-011, AC6-006 y AC6-008) fallan al comparar `MENSAJE_GENERICO`, porque antes de `b7b9a84` el mensaje era solo "Correo o contraseña incorrectos." (la regla del bloqueo se agregó después). En AC4-002, AC4-005 y AC4-006 el mensaje de la aserción muestra la variante enviada, pero la comparación que falla es la misma. Es un cambio de requisito, no un defecto de entonces.
  - No todo el tramo 13–20 es anacronismo. AC5-003, AC5-005 y AC5-008 fallaban por un defecto real de esa época: el mensaje "Cuenta bloqueada… en N minutos" revelaba el bloqueo y permitía enumerar cuentas. AC3-003 fallaba porque el correo distinguía mayúsculas. `b7b9a84` corrigió ambos: esos fallos históricos son verdaderos positivos.
  - Commits 9–12: AC6-002 falla porque el enlace "Volver" apuntaba a `/login/`, la puerta de ese momento.
- **Efecto:** no afecta la salud. Sí alimenta `sin_passed` y "Primer commit PASSED".
- **Cómo solucionarlo:** en la herramienta, clasificar como "no aplica" los fallos por `ImportError`, `NoReverseMatch` o error de colección y mostrarlos distinto de un `AssertionError`.

### FP-10. Normalización frágil en AC4-004 y AC5-010 (riesgo futuro)

- **Qué pasa:** `_normalizar` usa `RE_VALOR_CORREO = (id="username" name="username" type="email" value=")`, que depende del orden exacto de los atributos. Si la plantilla reordena atributos o agrega uno entre ellos, el valor del correo deja de reemplazarse y ambos tests fallan sin que haya enumeración de usuarios.
- **Cómo comprobarlo:** cambiar localmente el orden de `type` y `name` en `_formulario_ingreso.html` y ejecutar los dos tests.
- **Cómo solucionarlo:** localizar el `<input>` con `name="username"` sin depender del orden. Por ejemplo, reemplazar `value="…"` solo dentro de la etiqueta que contenga `name="username"`, o reutilizar `_extraer_atributos`.

### FP-11. Muestras copiadas (riesgo bajo)

- **Qué pasa:** cuando `qa_deps.py` decide que el código del que depende un test no cambió, la herramienta reemplaza 1 de 3 repeticiones con un valor copiado del commit anterior. Las otras 2 se ejecutan de verdad.
- **Muestreo realizado:** las copias revisadas están bien justificadas. Por ejemplo, `45106e9` solo tocó `_formulario_ingreso.html`, que AC3-001 no renderiza.
- **Efecto:**
  - En tiempo, la copia solo puede bajar el mínimo, lo que suaviza una regresión.
  - En memoria, como solo una repetición mide, la mediana mezcla el valor anterior con el nuevo. Aparecen valores como `0.980875` encadenados entre `27d62e3` y `5980ffd`.
- **Cómo solucionarlo:** no usar las filas copiadas para la memoria, o dejarlas marcadas y fuera de la mediana.

### FP-12. Las fechas del informe son de ejecución, no de commit (cosmético)

- **Qué pasa:** "Evolución por commit" y "Primer commit PASSED" muestran la fecha de `fecha_ejecucion`. Por eso 46 commits aparecen el 2026-12-14, cuando la historia va de 2026-08-31 a 2026-11-23.
- **Cómo solucionarlo:** obtener la fecha con `git show -s --format=%ci <hash>`.

### FP-13. El informe generado se detecta como `.md` de historia (verificar)

- **Qué pasa:** `inspectMdFormat` (en `features/project-route/project-route.js`) acepta un `.md` si contiene `## Historia de Usuario` o `## Criterios de Aceptación`, sin distinguir mayúsculas. `informe_us-01_50acfac.md` tiene ambos encabezados, así que la herramienta podría ofrecerlo como candidato de la US-01.
- **Cómo comprobarlo:** revisar en la herramienta qué `.md` queda asociado a US-01.
- **Cómo solucionarlo:** que la herramienta ignore `informe_*.md`, o que el informe cambie esos encabezados. Este documento evita esos patrones a propósito.

---

## 5. Falsos negativos

### FN-1. `sin_passed` ocultaba tres defectos reales

La etiqueta junta en una sola categoría "la funcionalidad no existía" y "la funcionalidad siempre estuvo mal". En los tres casos siguientes, desde el primer commit en que la prueba es aplicable falla la misma aserción hasta `50acfac`.

| Caso | Aplicable desde | Mensaje constante | Causa en `main` | Prioridad |
| --- | --- | --- | --- | --- |
| AC1-003 | `73fdaab` (24) | `La redirección desde /login/ perdió el parámetro ?next=.` | `src/oev/urls.py`: `RedirectView` de `login/` sin `query_string=True` (la ruta `admin/login/` sí lo usa) | Media |
| AC2-004 | `283a6c6` (13) | `assert 'get' == 'post'` | `_formulario_ingreso.html`: `<form id="ingreso">` sin `method` | Alta |
| AC5-009 | `283a6c6` (13) | `assert False` (la cuenta no se bloquea) | `personas/views.py` `entrar`: busca la cuenta con `email__iexact` sobre el correo sin recortar, mientras `AuthenticationForm` sí lo recorta | Crítica |

Detalle de AC5-009, verificado en el código de Django 5.2.17 del venv: `UsernameField` hereda de `CharField` con `strip=True`.

- Con `"  solicitante@uach.cl  "`, `usuario` queda en `None`, el fallo no se cuenta y no se revisa `esta_bloqueado`, pero el formulario autentica.
- Una cuenta bloqueada entra con la clave correcta y además se le reinicia el bloqueo.
- Un atacante puede probar contraseñas sin límite.

**Procedimiento para los próximos `sin_passed`:**

1. Revisar los mensajes por commit (sección 7.3).
2. Descartar el tramo con `ImportError`, `NoReverseMatch` o errores de colección.
3. Si desde ahí hasta HEAD falla siempre la misma aserción del oráculo, es un defecto: escribir `!sin_passed` y una Observación QA para el desarrollador.

### FN-2. AC1-004 no muestra R-A

Por FP-6, su puntuación de Consultas es 100 aunque sufre el mismo +2 que AC4-001.

### FN-3. AC1-002 no ejerce el caso de token manipulado

`cliente_csrf` nunca obtiene la cookie `csrftoken`. Los dos POST se rechazan por "CSRF cookie not set", no por "token incorrecto". El caso con `csrfmiddlewaretoken` manipulado prueba lo mismo que el caso sin token.

**Corrección:** hacer primero `cliente_csrf.get(url)` (deja la cookie) y luego el POST con el token alterado. Actualizar el guion de Ejecución en el `.md` y el comentario del código con el mismo texto.

### FN-4. Brechas de cobertura sugeridas

1. **Bypass del bloqueo aislado:** cuenta ya bloqueada (como en AC5-003) más POST con `"  solicitante@uach.cl  "` y la clave correcta. Debe responder 200 sin sesión. Hoy respondería 204. AC5-009 lo cubre, pero falla antes, en el conteo, y no distingue los dos modos de fallo.
2. **Concurrencia del contador:** `_registrar_fallo` lee, suma y guarda `intentos_fallidos`, así que con peticiones simultáneas se pierden incrementos. Se puede probar con `TransactionTestCase` e hilos, o se puede validar por revisión de código si se adopta `update(F(...) + 1)`.
3. **Envío sin JS:** un GET con `username` y `password` ya está cubierto (AC2-004). Falta, si el equipo implementa la respuesta sin htmx, un POST sin cabecera `HX-Request` que espere `302`.

---

## 6. Cambios aplicados al `.md` de la historia

- Los 43 casos de `docs/tests/us-01-inicio-de-sesion.md` tienen ahora `6. **Etiqueta QA (Prioridad):**` y `7. **Observación QA (Comentario):**`, en el orden y formato que escribe la herramienta (antes de `8. **Etiquetas:**` o de `#### Notas:`).
- Distribución: 1 Crítica (AC5-009), 1 Alta (AC2-004), 1 Media (AC1-003), 27 Baja y 13 Sano.
- AC1-003, AC2-004 y AC5-009 pasan de `sin_passed` a `!sin_passed`. Como la verificación de etiquetas solo evalúa las que no están escritas, la herramienta no las volverá a marcar.
- Al cargar el CSV con este `.md`, los tres tests entran a la salud global con 0, y la salud global baja de 85 a aproximadamente 79.
- Las 27 observaciones Baja describen R-A, R-B o R-C con el número exacto de guardados y consultas de cada test. Corregir R-A en `Usuario.save()` (coordinando con US-08) resuelve también R-C. Cuando se corrija, conviene regenerar el CSV con `--reemplazar` y revisar que las consultas de esos tests vuelvan a los valores de antes de `2aa7fc9`.

---

## 7. Cómo verificar

> Ejecutar `pytest` agrega filas a `docs/tests/1-us-01.csv` (o a `docs/tests/otros.csv` si el test no tiene marcador de historia), porque `pytest_sessionfinish` escribe siempre ahí. Antes de comprobar algo a mano, respaldar el CSV o restaurarlo después.

### 7.1. Ver el SQL de un guardado del usuario (R-A y FP-1)

Crear un archivo temporal `src/personas/tests/test_qa_tmp.py` (sin marcador `us01`) y borrarlo después:

```python
import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext

from personas.models import Usuario

pytestmark = pytest.mark.django_db


def test_sql_de_un_guardado():
    usuario = Usuario.objects.create_user(email="qa.tmp@uach.cl", password="x")
    with CaptureQueriesContext(connection) as ctx:
        usuario.intentos_fallidos = 1
        usuario.save(update_fields=["intentos_fallidos"])
    print([q["sql"].split()[0] for q in ctx.captured_queries])
```

```sh
pytest src/personas/tests/test_qa_tmp.py -s -p no:cacheprovider
```

Hoy imprime `['SAVEPOINT', 'UPDATE', 'RELEASE']`. Tras corregir R-A debe imprimir `['UPDATE']`.

### 7.2. Series de un test desde el CSV

```sh
python3 - "$1" <<'EOF'
import csv, statistics as st, sys
from collections import OrderedDict, defaultdict
test = sys.argv[1] if len(sys.argv) > 1 else "test_ac3_001_inicio_sesion_exitoso_redireccion_panel"
filas = list(csv.DictReader(open("docs/tests/1-us-01.csv", encoding="utf-8")))
commits = list(OrderedDict((f["git_version"][:7], 1) for f in filas))
por = defaultdict(list)
for f in filas:
    if f["nombre_caso_prueba"] == test and f["resultado_final"] == "PASSED":
        por[f["git_version"][:7]].append(f)
for i, c in enumerate(commits):
    fs = por.get(c)
    if not fs:
        continue
    med = lambda k: st.median(float(f[k]) for f in fs)
    mem = [f["memoria_peak_mb"] for f in fs if f["memoria_peak_mb"]]
    print(i, c, "ejec", min(float(f["duracion_ejecucion"]) for f in fs),
          "q", med("consultas_db"), "r", med("consultas_lectura"), "w", med("consultas_escritura"),
          "dup", med("consultas_duplicadas"), "mem", mem)
EOF
```

Para comparar FP-4, ejecutarlo con AC3-001 y con AC3-005 (cambiar `test`).

### 7.3. Mensajes de error por commit (para decidir `sin_passed` o `!sin_passed`)

```sh
python3 - <<'EOF'
import csv
from collections import Counter, OrderedDict
test = "test_ac5_009_prevencion_evasion_bloqueo_variaciones_correo"
filas = [f for f in csv.DictReader(open("docs/tests/1-us-01.csv", encoding="utf-8"))
         if f["nombre_caso_prueba"] == test]
previo = None
for c in OrderedDict((f["git_version"][:7], 1) for f in filas):
    msj = Counter(f["mensaje_error"][:120] for f in filas if f["git_version"][:7] == c)
    if msj != previo:
        print(c, dict(msj))
    previo = msj
EOF
```

### 7.4. Reproducir los tres defectos sin pytest (con la app levantada, puerto 3006 por defecto)

```sh
# AC1-003: la cabecera Location pierde ?next=
curl -sI 'http://localhost:3006/login/?next=/solicitar/mis-solicitudes/' | grep -i '^location'

# AC2-004: el formulario no declara method
curl -s http://localhost:3006/solicitante/entrar/ | grep -o '<form id="ingreso"[^>]*>'
```

AC5-009 requiere una cuenta y el token CSRF. La forma más segura de reproducirlo es el propio test, o la variante de FN-4.1 en una base de pruebas.
