# Conclusiones del cruce: informe US-15 (de79529) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-24 |
| Rama | `fix/casos-prueba` (sobre `main` en `de79529`) |
| Informe analizado | `docs/tests/informe_us-15_de79529.md` (34 tests, 66 commits, salud global 76/100, 0 excluidos por etiqueta) |
| Datos crudos | `docs/tests/1-us-15.csv` (9209 filas más el encabezado, 20 columnas) |
| Casos documentados | `docs/tests/us-15-checkout-de-constancia.md` |
| Implementación de las pruebas | `src/uso/checkout/tests/test_checkout_de_constancia.py`, con `src/conftest.py` (fixture `fases`) y `src/utiles_pruebas.py` |
| Código revisado (solo lectura) | `src/uso/checkout/views.py` (`checkout`, `buscar`, `editar_checkout`, `historial_checkout`), `src/uso/checkout/services.py` (`guardar_reporte`), `src/uso/checkout/forms.py`, `models.py`, `historial.py`, `permissions.py` y `pdf.py`; `src/uso/views.py` (`bloques`, pestaña Sanciones) y `src/uso/services.py`; `src/solicitudes/models.py` (`inasistencias`, `estado_clave`); `src/oev/urls.py`; plantillas de `uso/checkout/` y `uso/bloques.html`; `docs/uso.md` |
| Motor de salud revisado | `../qa-metricas`: `src/domain.js` y `config.json`; `docs/pendientes-calculo-de-salud.md` |
| Heredado del ciclo anterior | 5 Observaciones QA (AC2-001 y AC3-001 Baja; AC6-001, AC6-003 y AC6-004 Alta); 0 Notas `Ajuste de salud:`, 1 `Posible falso positivo:` (AC7-002), 0 `Costo explicado:`, 0 `Depende de ADR` |
| Supuestos | (1) `de79529` es el último commit del informe, del CSV y de `main`, y el único informe de la herramienta para US-15. (2) Las reproducciones usan SQLite (`DB_ENGINE=sqlite3`) en una copia del scratchpad. Para la pestaña Sanciones se reemplazó `ArraySubquery`, que solo existe en PostgreSQL, por un valor vacío: solo cambia la columna de áreas. (3) AC7 exige el señalamiento para el administrador aunque no diga en qué vista. Como no está en ninguna, AC7-002 se clasifica como defecto real y no como posible falso positivo (D-2). (4) `../qa-metricas/config.json` tiene cambios locales sin commit, solo en la ruta y en los bloques del informe; no tocan los parámetros de la salud |

Este documento es la única salida del pipeline 3. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta: cada hallazgo lleva su destino y lo aplica el pipeline 4 (`docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`).

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-5)
5. Defectos reales (D-1 a D-3) y observaciones reales menores (R-1)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-15? Un **falso positivo de salud** es una métrica baja que no se debe a US-15: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Los veredictos y los destinos son los del pipeline 3 del ciclo QA (`docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, sección 10). Cada punto de «Qué hacer» empieza con su destino: A.1 Observación QA, A.2 corrección por código, A.3 `posible_falso_positivo`, A.4 Nota y ajuste de salud, A.5 ADR, A.6 informe rezagado, B pendientes de la herramienta.

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n, con su tipo: FP, X, V, documental u operativo) y cada test las cita. Los defectos reales son D-n y las observaciones reales menores R-n (sección 5).

---

## 2. Resumen

1. **De los 34 tests, 24 están sanos, 6 tienen un defecto real y 4 prueban algo no implementado.** Defecto real: AC2-001 (R-1), AC3-001 (D-3), AC6-001, AC6-003 y AC6-004 (D-1), y AC7-002 (D-2). No implementado: AC8-001 a AC8-004. Sanos: los demás. Ninguno es «Resultado real, salud FP», «Resultado real, costo necesario» ni «Posible FP del resultado».
2. **Hay tres defectos reales, dos de prioridad Alta, y una observación real menor; los cuatro se confirmaron fuera de pytest.** D-1 (Alta): la ausencia marcada en el check-out no cuenta como inasistencia (E1). D-2 (Alta): ninguna vista del administrador señala los bloques sin check-out (E3). D-3 (Baja): dos mensajes de error del check-out son los que Django trae por defecto (E4). R-1 (Baja): cada envío inserta las respuestas de a una, 8 consultas de más con el listado inicial (E5).
3. **La salud baja solo por los 8 tests que nunca pasan, y no hay ninguna regresión de US-15.** Cuatro son de D-1 y D-2 y cuatro de AC8, que no existe. Los 26 tests que pasan tienen 100. Ningún test falla después de su primer PASSED.
4. **La salud global es 76/100 en la herramienta, 76/100 en la reproducción M1 (76,47, igual en los 34 tests) y 87/100 prevista tras el consumo (86,67).** La previsión solo agrega `sin_implementacion` a los cuatro casos de AC8. No hay artefactos demostrables que quitar: sin ellos la salud es la misma, 86,67.
5. **No hay falsos positivos del resultado, pero cinco tests sanos dejan escenarios sin cubrir.** Siete cambios introducidos a propósito en el código pasan inadvertidos para las suites de US-15, US-14 y US-20 (E7). Las ampliaciones propuestas para AC2-005, AC3-002, AC3-004, AC3-005 y AC4-003 los detectan todos y pasan con el código actual (E8, C-4).
6. **Las cinco Observaciones QA heredadas siguen vigentes y el posible falso positivo de AC7-002 queda resuelto como defecto real.** Cambian las cifras de AC2-001 (de 19 a 29 consultas, no de 19 a 31), el alcance de AC3-001 (son dos mensajes, no uno) y el commit de referencia de las otras cuatro. No había Notas de ajuste ni se propone ninguna.
7. **No hay riesgos operativos.** El CSV no tiene filas ajenas a la primera línea de `main` (0 de 9209). La huella de integridad (292 archivos) se comprobó al cerrar con `sha256sum -c`, sin diferencias.

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación en Python del cálculo de salud de `domain.js` con `config.json` | Reproduce los 34 puntajes y la global: 76,47. Los 26 tests que pasan tienen 100 y ninguna métrica bajo 100. Con ella se calcularon los escenarios de la sección 7 |
| M2 | Serie por commit de cada métrica y commit de cada salto (script 12.1); filas ajenas (12.3) | Solo `72ac1e6` (#50, US-20) cambia las consultas de algún test. Pico de memoria de 1,8 MB en `561bba1` (#53) y `d7a12ff` (#54), que `72ac1e6` revierte (C-3). 0 filas ajenas |
| M3 | Tramos de resultado por commit con su mensaje (script 12.2) | ERROR en los 34 tests de `e940d8f` a `2865189` (37 commits, C-1). Desde `0036d3b` (29 commits) pasan 11 tests; desde `da01bef` (27 commits), 2 más; desde `72ac1e6` (17 commits), otros 13. Nunca pasan AC6-001, AC6-003, AC6-004 y AC7-002. Los 4 de AC8 están en SKIPPED, sin ningún FAILED |
| M4 | Ruido de memoria sobre código idéntico: `50acfac`, `eed76db` y `d9c19fc` frente al commit anterior | 78 pares. Pico: mediana 0,55 KB, p90 1,60, máximo 3,05. Final: mediana 0,60 KB, p90 1,64, máximo 3,10. Todo bajo el piso de 8 KB |
| M5 | Lectura completa de los 34 casos, sus funciones, `conftest.py`, `utiles_pruebas.py`, el código de `main` y los ADR | Script de trazabilidad: 34 casos, 0 problemas. Una fase mal ubicada sin efecto en las métricas (AC6-001) y escenarios sin cubrir (C-4) |
| E0 | Consultas de la Ejecución de cada test, contadas fuera de pytest | Iguales a las del CSV en todos los tests |
| E1 | Reserva confirmada de dos bloques con `asistencia=no` en ambos | Aviso «Inasistencia registrada. No se requiere revisión de la sala.» y los dos check-outs con `asistio=False`, pero `inasistencias()` devuelve 0. Mis solicitudes dice «Confirmada» y la pestaña Sanciones muestra 0 inasistencias para Rosa. Confirma D-1 |
| E2 | Corrección en memoria de `inasistencias()`, en tres variantes | Con `Exists` sobre los check-outs `asistio=False`, AC6-001 a AC6-004 pasan, y corregir la ausencia a asistencia vuelve la cuenta de 1 a 0. Con un `JOIN`, AC6-004 falla porque cuenta dos veces. Contando cualquier check-out, falla AC6-002 |
| E3 | Recorrido de 20 rutas con una cuenta solo Administrador y un bloque terminado sin check-out | Ninguna muestra el bloque pendiente. `/apoyo/` responde `302` a `/apoyo/entrar/`. Una cuenta con los roles Administrador y Apoyo sí lo ve. Confirma D-2 |
| E4 | Observaciones finales de 2, 9 y 10 caracteres, y un texto llamado `.png` como foto | «Asegúrese de que este valor tenga al menos 10 carácter(es) (tiene2).», lo mismo con «(tiene9)», y 10 se aceptan. La foto falsa responde «Envíe una imagen válida. El fichero que ha enviado no era una imagen o se trataba de una imagen corrupta.» Confirma D-3 |
| E5 | Un envío completo con 1, 9 y 20 preguntas, por tabla, con y sin `bulk_create` | 14, 22 y 33 consultas: una más por pregunta. Con `bulk_create`, 14 siempre. AC2-001 baja de 29 a 21, AC5-001 de 22 a 14 y AC3-001 de 104 a 80, y la suite da los mismos resultados. Confirma R-1 |
| E6 | Comportamientos sin caso: foto de integridad GIF, falsa o de 5 MB y 1 byte; observación de un incumplimiento de 9 caracteres, en blanco y de 10; `POST` a reservas que no corresponden; evidencia pedida por un validador; `/media/` directo; código en la observación de un incumplimiento y en las recomendaciones; edición a los 10 minutos exactos | Todo correcto: se rechaza lo que corresponde, el validador va a `/apoyo/entrar/`, `/media/` responde `404`, el código sale escapado y la edición se acepta a los 10 minutos exactos y se rechaza un microsegundo después. Sin defectos: son huecos de cobertura (C-4) |
| E7 | Siete cambios introducidos en el código de la copia (mutantes), con las suites de US-15, US-20 y US-14 | Los siete sobreviven (lista en C-4) |
| E8 | Las ampliaciones de C-4 aplicadas a cinco tests en la copia | Los 26 tests que pasaban siguen pasando con el código actual, y cada uno de los siete mutantes hace fallar al menos un test ampliado |
| E9 | Quitar el `@transaction.atomic` interno de `guardar_reporte`; segundo envío del mismo bloque | Sin la transacción anidada, 27 → 25 sentencias; las consultas que cuenta la herramienta no cambian. El segundo envío redirige sin ningún aviso, como describe ADR-15-05 |
| E10 | Seis tests en `2865189` y en `ca284f5` con el import de `uso.checkout.models` protegido con `try` | En `2865189` pasa AC7-001. AC1-001, AC1-004 y AC7-004 fallan en su aserción, AC1-005 necesita `FormularioCheckout` para armar su envío y AC8-001 queda en `skip`. En `ca284f5` la colección falla antes, por `solicitudes.models` (C-1) |
| P1 | La suite de US-15 en la copia, 3 veces, con `DB_ENGINE=sqlite3` | Las 3 veces: 26 passed, 4 failed (AC6-001, AC6-003, AC6-004 y AC7-002) y 4 skipped, de 10 a 11 s. Coincide con la última columna del informe. AC6-003 se detiene aquí en el motor (`ArraySubquery`) y no en su aserción, que se comprobó con E1 y E2 |

**Límites del método.**

- Las reproducciones usan SQLite y la herramienta PostgreSQL. Las consultas coinciden (E0), pero no se comparan tiempos ni memoria entre motores.
- El `select_for_update` de la vista no bloquea en SQLite. El envío realmente simultáneo no se reprodujo: AC4-002 lo simula en secuencia, como acepta ADR-G-12.
- E3 cubre las rutas que el administrador tiene hoy en `oev/urls.py`. No dice cuál debería mostrar el pendiente: eso es ADR-G-20.
- La causa del pico de memoria de C-3 no se identificó. Solo se sabe en qué tests aparece y en cuáles no.
- E7 prueba siete cambios elegidos al leer el código. No es una medida completa de la cobertura.
- E10 cubre dos commits y seis tests, no los 37 commits del tramo en ERROR.

---

## 4. Causas transversales

### C-1. Commits anteriores al check-out (FP)

**Qué pasa.** El `.py` importa al inicio `Checkout`, `FormularioCheckout` y `FotoIntegridad`, que nacen en `0036d3b`. En los 37 commits anteriores la colección falla y los 34 tests quedan en ERROR. Después hay dos tramos de FAILED anteriores a cada funcionalidad: hasta `da01bef` (#44) el panel ofrecía el check-out de reservas no confirmadas, y hasta `72ac1e6` (#50) no existían el paso de asistencia, la foto final, la edición ni el historial de check-out.

**Tests afectados.** Los 34 en el tramo de ERROR; AC1-004 y AC7-004 hasta `da01bef`; los otros 13 que pasan desde `72ac1e6`, y los cuatro que nunca pasan, hasta ese commit.

**Evidencia.** M3 y E10. Con el import protegido, solo AC7-001 pasa en `2865189`, de los seis tests probados.

**Cómo comprobarlo.** Script 12.2 sobre cualquier test y `git show 2865189:src/uso/checkout/models.py`, que no existe.

**Destino.** Nada. Las filas ERROR y FAILED no entran en la salud de un test que pasa. Proteger el import obligaría a cuidar también la limpieza común a todos los tests, para ganar historia en uno que ya tiene 100.

### C-2. El escalón de US-20 absorbido por la mediana (FP)

**Qué pasa.** `72ac1e6` (#50) reescribió el check-out con el listado configurable de US-20 y sumó 10 consultas a cada envío completo: 9 escrituras y 1 lectura. Los tests que ya pasaban suben en ese commit. Los otros 13 empiezan ahí su serie, así que su 100 es «por construcción»: comparan el código nuevo consigo mismo. En ambos casos la salud no muestra el costo evitable de R-1.

**Tests afectados.** Con escalón en las consultas: AC2-004 (38 → 48), AC4-001 (27 → 36), AC5-001 y AC5-002 (12 → 22). Con la serie desde `72ac1e6`: AC1-001, AC1-002, AC2-001, AC2-003, AC3-001 a AC3-004, AC4-002, AC4-003, AC5-003, AC6-002 y AC7-003.

**Evidencia.** M2: 17 de los 29 commits con PASSED son posteriores al escalón, así que la mediana ya es el valor nuevo. Después de `72ac1e6` ningún test cambia sus consultas.

**Cómo comprobarlo.** Script 12.1 sobre AC5-001: el único salto es +10 en `72ac1e6`.

**Destino.** Nada en la salud: el cambio es del propio check-out y no hay artefacto que descontar. La parte evitable va en R-1 (A.1).

### C-3. Pico de memoria de 1,8 MB en `561bba1` y `d7a12ff` (FP)

**Qué pasa.** La memoria de pico y la final suben unos 1877 KB en `561bba1` (#53, US-12), siguen así en `d7a12ff` (#54, US-02) y vuelven en `72ac1e6`. El salto depende de dónde está la primera petición del test, no de lo que prueba. Aparece si es la primera de la Ejecución y no aparece si el Setup ya hizo una.

**Tests afectados.** De los que pasaban en esos commits: AC1-003, AC1-004, AC1-005, AC2-002, AC2-004, AC2-005, AC4-001, AC5-001, AC5-002, AC7-001 y AC7-004. No lo tienen AC3-005 ni AC4-004, con la petición previa en Setup. AC5-003, que en esos commits aún fallaba, tampoco.

**Evidencia.** El salto mide entre 1875 y 1878 KB en tests que hacen cosas muy distintas, lo que apunta a algo que se inicializa una sola vez en el proceso. No cambia ningún puntaje. Sí engaña a `escalonPersistenteDe`, que en AC2-002, AC2-004, AC2-005, AC4-001, AC5-001 y AC5-002 elige `561bba1` como subida persistente e informa 1876 KB. En AC2-002, lo que persistió es la subida de unos 190 KB de `72ac1e6`.

**Cómo comprobarlo.** Script 12.1 sobre AC1-003 (0,23 → 2,07 → 0,24 MB) y sobre AC3-005 (sin pico).

**Destino.** B, en dos puntos. Es evidencia para P-1 (un test de control vacío por commit). También es otro caso de la mejora de `escalonPersistenteDe` que proponen las conclusiones de US-05: medir lo que persiste y no el salto del commit. Sin A.4: ningún puntaje baja.

### C-4. Escenarios del criterio que ningún caso cubre (FP del resultado)

**Qué pasa.** Siete cambios que rompen una regla de US-15 pasan todas las pruebas. El código actual es correcto en los siete puntos (E6), así que no son defectos: si alguien los rompe, ninguna prueba avisa.

| Mutante | Regla que rompe | Caso que lo detectaría |
| --- | --- | --- |
| El mínimo de la observación de un incumplimiento baja de 10 a 5 caracteres | AC2, AC3 | AC2-005 |
| La observación de un incumplimiento no se guarda | AC3 | AC2-005 y AC3-005 |
| La foto de integridad no valida tipo ni tamaño | AC3 | AC3-002 |
| Un validador puede ver las fotos | AC3-004 | AC3-004 |
| La observación de un incumplimiento se muestra sin escapar | AC3-005 | AC3-005 |
| Las recomendaciones finales se muestran sin escapar | AC3-005 | AC3-005 |
| La edición se cierra justo a los 10 minutos | AC4 | AC4-003 |

**Tests afectados.** AC2-005, AC3-002, AC3-004, AC3-005 y AC4-003. Su resultado es verdadero: falta alcance.

**Evidencia.** E6, E7 y E8.

**Cómo comprobarlo.** Bajar a 5 el mínimo de `src/uso/checkout/forms.py`, línea 117, en una copia y ejecutar la suite: sigue en 26 passed.

**Destino.** A.2, con el mismo texto en el `.md` y en el `.py`:

- **AC2-005.** Ejecución, segundo guion: «Enviarlo de nuevo con foto y con la observación `"Falta una"`, de 9 caracteres.» Guion nuevo al final: «Leer que no hay check-out y enviarlo una cuarta vez con la observación `"Mesa sucia"`, de 10 caracteres, y su foto.» Verificación, último guion: «Los tres primeros envíos no registran el check-out.» Guion nuevo: «El cuarto se acepta (`302`) y la observación `"Mesa sucia"` queda guardada con su respuesta.» El Teardown elimina también el check-out.
- **AC3-002.** Ejecución, guion nuevo: «Enviar `"No"` en `"¿La sala está sin basura ni objetos personales?"` con su observación y, como foto de integridad, una imagen GIF real.» Verificación: «Los tres envíos responden `200 OK` con el aviso de revisión.» y «El GIF, como foto final o como foto de integridad, indica `"Usa una imagen JPEG, PNG o WebP de hasta 5 MB."` junto a su campo.»
- **AC3-004.** Setup: «Clientes sin sesión, de solicitante, de validador y de administrador.» Verificación: «Sin sesión, como solicitante o como validador redirige con `302` al ingreso `/apoyo/entrar/`.»
- **AC3-005.** Setup, guion nuevo tras el del check-out: «El mismo registro tiene un `"No"` con la observación `"<script>alert(2)</script> en el piso"` y su foto, y las recomendaciones `"<script>alert(3)</script> y ventilar"`.» Verificación: «El registro muestra escapadas las observaciones, la observación del incumplimiento y las recomendaciones, y nunca la etiqueta `<script>`.» Las recomendaciones existen desde `72ac1e6`: el caso dejará de pasar en los 12 commits anteriores y su serie empezará ahí.
- **AC4-003.** Ejecución: «Abrir la edición como su autor y, con el reloj a los 10 minutos exactos del registro, enviar un cambio a inasistencia.» Verificación: «… aunque lo editó a los 10 minutos …», con `editado_en` igual al registro más 10 minutos. En la Nota, «A los 10 minutos exactos todavía puede; el caso prueba un segundo después» pasa a «El caso prueba los 10 minutos exactos, cuando todavía puede, y un segundo después».

### C-5. Textos desactualizados en los casos y en los ADR (documental)

**Qué pasa.** Cinco textos ya no coinciden con la medición o con el repositorio:

1. La Nota de AC1-002 cita ADR-15-04, que volvió a ser ADR-G-15.
2. La Observación QA de AC2-001 dice «de 19 a 31 sentencias». La medición actual da de 19 a 29 consultas, porque ya no cuenta las marcas de transacción.
3. Las Observaciones QA de AC3-001, AC6-001, AC6-003 y AC6-004 citan `d9c19fc`; siguen iguales en `de79529`.
4. La fila «Criterios» de ADR-G-05 dice que US-10 y US-12 no tienen documento de casos, y ADR-G-21 dice lo mismo de US-09. Los tres existen.
5. ADR-G-20 dice que AC7-002 queda como `posible_falso_positivo`, lo que cambia con D-2.

**Tests afectados.** AC1-002, AC2-001, AC3-001, AC6-001, AC6-003, AC6-004 y AC7-002.

**Evidencia.** `docs/adr/adr-us-15-checkout-de-constancia.md` («ADR-15-04 … volvió a `adr-general.md` como ADR-G-15»), M2, y los archivos `us-09-…md`, `us-10-…md` y `us-12-…md` de `docs/tests/`.

**Cómo comprobarlo.** `grep -n 'ADR-15-04' docs/tests/us-15-checkout-de-constancia.md` y `grep -n 'documento de casos' docs/adr/adr-general.md`.

**Destino.** A.4 en la Nota de AC1-002 («(ADR-G-15)» en vez de «(ADR-15-04)»). A.1 en las Observaciones QA (sección 5). A.5 en el texto de ADR-G-05, ADR-G-20 y ADR-G-21, sin cambiar sus decisiones.

---

## 5. Defectos reales y observaciones reales menores

### D-1. La ausencia marcada en el check-out no cuenta como inasistencia (Alta). Casos AC6-001, AC6-003 y AC6-004

**Qué pasa.** Al marcar «No, no asistió», el sistema avisa «Inasistencia registrada», pero la reserva no suma en ninguna parte. No está en `Solicitud.objects.inasistencias()`, la pestaña Sanciones muestra 0 y Mis solicitudes la sigue mostrando como «Confirmada». Los tres tests fallan en su aserción desde `72ac1e6` (#50), cuando existe el paso de asistencia, hasta `de79529`.

**Causa.** `inasistencias()` (`src/solicitudes/models.py`, línea 62) solo cuenta las reservas aceptadas que llegaron a su día sin confirmar y las canceladas en su semana; su docstring dice que «el check-out no anota ausencias». `estado_clave` (línea 218) tampoco mira el check-out.

**Reproducción.** E1, y E2 con la corrección aplicada.

**Corrección.** Agregar a `inasistencias()` las reservas con algún check-out `asistio=False`, con `Exists` y no con un `JOIN`, que contaría una vez por bloque. Actualizar el docstring. Reflejar la ausencia en `estado_clave` con el texto que fije ADR-G-21. Ajustar `docs/uso.md`: la tabla de Sanciones (línea 794), el detalle (línea 816) y la frase «Registrar inasistencia no aplica sanciones automáticas en este flujo» (línea 1009), que debe decir que la ausencia sí cuenta aunque la sanción no sea automática.

**Impacto.** Quien administra decide las sanciones sin ver las ausencias comprobadas en la sala, contra lo que decidió ADR-G-05. El dato no se pierde: `Checkout.asistio` queda guardado y contará al corregirlo. Al corregirlo, AC6-002 protege contra contar también las asistencias (E2).

**Destino.** A.1 (Alta): las tres Observaciones QA siguen, con `de79529` como referencia y la indicación del `Exists`. A.5: ADR-G-21, pendiente, fija la etiqueta visible que nombra AC6.

### D-2. Ninguna vista del administrador señala los bloques sin check-out (Alta). Caso AC7-002

**Qué pasa.** AC7 pide que un bloque sin check-out quede señalado como pendiente también para el administrador. Con una cuenta solo Administrador no aparece en ninguna de las 20 rutas probadas. `/apoyo/` lo lleva a `/apoyo/entrar/` y el historial de check-out solo lista los registrados. El test falla en su aserción desde `72ac1e6`; antes no existía el historial.

**Causa.** `bloques` (`src/uso/views.py`, líneas 30 y 31) exige el rol de apoyo con `es_apoyo`, e `historial_checkout` (`src/uso/checkout/views.py`, línea 129) parte de los `Checkout` existentes.

**Reproducción.** E3.

**Corrección.** La que decida ADR-G-20: dar al administrador acceso a la vista de bloques de US-14, que ya muestra el pendiente (propuesta de QA), o mostrar los bloques terminados sin registro en una vista propia, por ejemplo el historial.

**Impacto.** Quien administra no puede saber qué bloques quedaron sin constancia, salvo que tenga además el rol de apoyo.

**Destino.** A.1 (Alta): Etiqueta y Observación QA nuevas en AC7-002, y se quita su Nota `Posible falso positivo:`. La duda era si el oráculo buscaba en la vista equivocada. E3 la resuelve: el señalamiento no está en ninguna, así que el criterio no se cumple con cualquiera de las opciones. A.5: ADR-G-20 decide la vista, y se actualiza su texto. Al cerrarlo, el oráculo del caso se ajusta a la vista elegida.

### D-3. Mensajes de error por defecto de Django en el check-out (Baja). Caso AC3-001

**Qué pasa.** Con observaciones finales de menos de 10 caracteres, el formulario responde «Asegúrese de que este valor tenga al menos 10 carácter(es) (tiene2).». Con un archivo que no es una imagen, responde «Envíe una imagen válida. El fichero que ha enviado no era una imagen o se trataba de una imagen corrupta.». El resto del check-out tutea, y al primero le falta un espacio. El de las observaciones viene de `72ac1e6`, que agregó el mínimo; el de la foto ya existía en la de integridad y ese commit lo extendió a la foto final.

**Causa.** En `src/uso/checkout/forms.py`, `observaciones` (líneas 71 y 72) define solo el mensaje `required` y le falta `min_length`; `campo_foto` (línea 14) no define `invalid_image`.

**Reproducción.** E4.

**Corrección.** Dar a los dos campos un mensaje propio, tuteando, y actualizar el literal de AC3-001 en el `.md` y en el `.py` en el mismo pull request (ADR-G-14). Para la foto sirve el mensaje que ya usa el GIF: «Usa una imagen JPEG, PNG o WebP de hasta 5 MB.»

**Impacto.** Solo de redacción: la validación es correcta.

**Destino.** A.1 (Baja): la Observación QA heredada sigue y suma el mensaje de la foto.

### R-1. Cada respuesta del check-out se inserta por separado (Baja). Caso AC2-001

**Qué pasa.** Desde `72ac1e6` (#50), un envío completo hace un `INSERT` por pregunta: 22 consultas con las 9 del listado inicial, 33 con 20 preguntas. AC2-001 pasa de 19 consultas (en las corridas FAILED anteriores) a 29, y AC5-001 y AC5-002 de 12 a 22. La vista además lee el mismo `Checkout` varias veces y busca dos veces el bloque.

**Causa.** `guardar_reporte` (`src/uso/checkout/services.py`) llama a `RespuestaCheckout.objects.create` dentro del ciclo (línea 56) y está decorada con `@transaction.atomic` (línea 10), dentro de la transacción de la vista. En `src/uso/checkout/views.py`, `buscar` se llama en las líneas 26 y 45.

**Reproducción.** E5 y E9.

**Corrección.** Crear las respuestas con `bulk_create`: el envío queda en 14 consultas sin importar cuántas preguntas haya. De paso, quitar el `@transaction.atomic` interno, que no cambia las consultas medidas. La comprobación dentro del bloqueo (línea 43) protege de los envíos simultáneos y se queda.

**Impacto.** El costo deja de crecer con el listado que arme el administrador. Guardar una respuesta por pregunta es lo que pide AC4-004; lo evitable es la forma.

**Destino.** A.1 (Baja): la Observación QA heredada sigue, con estas cifras.

---

## 6. Análisis test por test

### AC1: Checklist por bloque finalizado

#### Caso AC1-001 · Checklist disponible al terminar el bloque

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits, desde `72ac1e6` hasta `de79529`. FAILED en los 12 anteriores (`assert None is not None`: no existía el formulario de asistencia) y ERROR antes de `0036d3b`.
- **Veredicto:** Sano.
- **Por qué:** 6 consultas en los 17 commits y 5 KB de deriva en la memoria. El reloj está fijado en el término exacto del bloque, así que prueba el límite del criterio.
- **Observaciones de la prueba:** El criterio dice «aprobada o confirmada» y el caso usa una confirmada. Una aceptada sin confirmar al llegar su día es «No confirmada», y AC1-004 prueba que no se revisa.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí: el resultado es estable y el caso opuesto lo cubre AC1-003, un segundo antes.

#### Caso AC1-002 · Ítems exigidos en el checklist

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores: la primera pregunta era sobre las paredes y no la de asistencia.
- **Veredicto:** Sano.
- **Por qué:** 19 consultas sin variación. La memoria de pico deriva 9,3 KB en 17 commits, sin ningún salto que supere la tolerancia.
- **Observaciones de la prueba:** Prueba el listado inicial, que es lo que fija AC1 desde ADR-G-15. La Nota cita el número antiguo de ese ADR (C-5).
- **Qué hacer:**
  - A.4: en la Nota, cambiar «(ADR-15-04)» por «(ADR-G-15)». Sin ajuste de salud.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC1-003 · Bloque aún no terminado

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`; ERROR antes.
- **Veredicto:** Sano.
- **Por qué:** 10 consultas para el `GET` y el `POST` rechazados, iguales antes y después de que US-20 reescribiera el check-out. El pico de memoria sube a 2,07 MB en `561bba1` y vuelve a 0,24 MB en `72ac1e6` (C-3).
- **Observaciones de la prueba:** Ninguna: usa un segundo antes del término y prueba abrir y enviar.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC1-004 · Bloque que no corresponde revisar

- **Salud:** 100.
- **Resultado:** PASSED en 27 commits, desde `da01bef` (#44, US-03). FAILED en `0036d3b` y `8d11c4c`: la reserva no confirmada respondía `200` en vez de `404`.
- **Veredicto:** Sano.
- **Por qué:** 26 consultas para cinco códigos, sin cambios desde que US-03 dejó de ofrecer las reservas no confirmadas. Memoria de pico en 0,33 MB, salvo los dos commits de C-3.
- **Observaciones de la prueba:** Solo abre el check-out (`GET`). E6 confirma que el `POST` también responde `404`, por la misma búsqueda del bloque.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí: los dos métodos comparten `buscar` y E6 los probó.

#### Caso AC1-005 · Check-out restringido al personal de apoyo

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`; ERROR antes.
- **Veredicto:** Sano.
- **Por qué:** 12 consultas para los tres clientes, constantes, con 0,20 MB de pico fuera de C-3. El acceso se decide antes de leer el bloque.
- **Observaciones de la prueba:** No incluye al administrador sin rol de apoyo. E3 muestra que también va a `/apoyo/entrar/`; si debe entrar o no es parte de ADR-G-20.
- **Qué hacer:** Nada propio: ADR-G-20 se trata en AC7-002.
- **¿Se descarta con certeza?:** Sí para los tres clientes que prueba.

### AC2: Ítems obligatorios marcados

#### Caso AC2-001 · Envío con todos los ítems respondidos

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores (`'Checkout' object has no attribute 'asistio'`).
- **Veredicto:** Defecto real (R-1).
- **Por qué:** El envío funciona, pero hace 29 consultas (19 lecturas y 10 escrituras), 9 de ellas `INSERT` de respuestas, uno por pregunta. Con `bulk_create` son 21 (E5). La salud no lo muestra porque la serie empieza en el mismo commit que trajo el costo (C-2).
- **Observaciones de la prueba:** El oráculo comprueba una respuesta por cada pregunta y el aviso. La redirección a la lista del día (US-14) es necesaria para leerlo y no ha cambiado de costo.
- **Qué hacer:**
  - A.1 (R-1): actualizar la Observación QA (Baja). «De 19 a 31 sentencias» pasa a «de 19 a 29 consultas»; se agrega que con 20 preguntas el envío hace 33 consultas, y que con `bulk_create` hace 14 con cualquier listado.
- **¿Se descarta con certeza?:** No se descarta: el costo se midió y se corrigió en la copia, con la suite en los mismos resultados.

#### Caso AC2-002 · Envío con ítems obligatorios sin marcar

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`; ERROR antes.
- **Veredicto:** Sano.
- **Por qué:** 24 consultas en toda la serie. `72ac1e6` subió la memoria de pico de 1,67 a 1,86 MB por el formulario más grande de US-20, y la mediana ya lo absorbió. La herramienta marca como subida persistente la de `561bba1`, que se revirtió (C-3).
- **Observaciones de la prueba:** Ninguna: comprueba que el error sale solo en la pregunta que falta, y en todas cuando faltan todas.
- **Qué hacer:** Nada propio. El escalón mal elegido va a B desde C-3.
- **¿Se descarta con certeza?:** Sí para el resultado y el puntaje.

#### Caso AC2-003 · Asistencia sin indicar

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores (`302 == 200`: la asistencia no se pedía y el envío se aceptaba).
- **Veredicto:** Sano.
- **Por qué:** 6 consultas, ninguna de escritura: el rechazo ocurre antes de guardar. La memoria cambia menos de 1 KB en toda la serie.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC2-004 · Respuestas manipuladas

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`; ERROR antes.
- **Veredicto:** Sano.
- **Por qué:** `72ac1e6` lo sube de 38 a 48 consultas, 9 de ellas escrituras nuevas del tercer envío, que se acepta (R-1), y 1 lectura. Desde entonces es constante.
- **Observaciones de la prueba:** Las lecturas entre envíos están en Ejecución porque hay que saber qué dejó cada uno antes del siguiente; la Nota lo explica.
- **Qué hacer:** Nada propio: el costo se corrige con R-1, en AC2-001.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC2-005 · Ítem incumplido sin antecedentes

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`; ERROR antes.
- **Veredicto:** Sano.
- **Por qué:** 36 consultas, todas de lectura porque los tres envíos se rechazan, sin cambios en la serie. El pico de memoria queda en 2,57 MB desde `72ac1e6`, contra 2,29 MB antes.
- **Observaciones de la prueba:** Usa `"daño"`, de 4 caracteres, y por eso no prueba el límite de 10: con el mínimo en 5 sigue pasando. Tampoco hay un caso que envíe un incumplimiento completo y lea la observación guardada: si no se guardara, nadie lo notaría (E7).
- **Qué hacer:**
  - A.2: observación de 9 caracteres en el segundo envío y un cuarto envío válido de 10 que queda guardado (texto en C-4).
- **¿Se descarta con certeza?:** Sí: el código rechaza 9 y acepta 10 (E6); lo que falta es la prueba.

### AC3: Observaciones e imagen de evidencia

#### Caso AC3-001 · Observaciones y fotografía de evidencia

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores (no existía el campo `foto_final`).
- **Veredicto:** Defecto real (D-3).
- **Por qué:** El comportamiento es correcto, pero el oráculo fija un literal que es el mensaje por defecto de Django, y E4 lo reproduce. Mide 104 consultas porque hace cinco peticiones y registra tres check-outs; 24 son evitables (R-1).
- **Observaciones de la prueba:** El literal incorrecto está en la prueba a propósito: al corregir el mensaje, el test falla y obliga a actualizarlo. Es lo que establece ADR-G-14.
- **Qué hacer:**
  - A.1 (D-3): la Observación QA sigue (Baja), con `de79529` como referencia. Agregar que `campo_foto` tampoco define `invalid_image` y responde con el mensaje de Django ante un archivo que no es una imagen.
- **¿Se descarta con certeza?:** No se descarta: los dos mensajes salen del código de `main`.

#### Caso AC3-002 · Archivo que no es una imagen válida

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores: sin foto final, no había aviso de revisión.
- **Veredicto:** Sano.
- **Por qué:** 29 consultas, 1 de escritura, y ningún check-out registrado: los dos archivos se rechazan. La memoria de pico se mantiene en 1,87 MB.
- **Observaciones de la prueba:** Solo prueba la foto final. La de integridad de un incumplimiento comparte la regla y ningún caso la cubre: sin su validación, las tres suites siguen pasando (E7). El texto llamado `.png` se rechaza con el mensaje de D-3, que el caso no afirma.
- **Qué hacer:**
  - A.2: agregar un envío con un GIF como foto de integridad (texto en C-4).
- **¿Se descarta con certeza?:** Sí: E6 comprobó que la foto de integridad rechaza un GIF, un archivo falso y uno de más de 5 MB.

#### Caso AC3-003 · Imagen que excede el tamaño máximo

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores (`302 == 200`: la imagen grande se aceptaba porque el campo no existía).
- **Veredicto:** Sano.
- **Por qué:** 36 consultas, 10 de ellas escrituras del envío de 5 MB exactos. El pico de 31,19 MB viene de las dos imágenes del propio caso y no varía ni 1 KB entre commits.
- **Observaciones de la prueba:** Ninguna: prueba los dos lados del límite.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-004 · Acceso restringido a la evidencia

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores (`NoReverseMatch` de `foto_cierre`).
- **Veredicto:** Sano.
- **Por qué:** 26 consultas para ocho descargas, sin saltos, y 0,52 MB de pico. Los check-outs se registran en Setup, así que la medida es solo la del acceso.
- **Observaciones de la prueba:** El criterio limita las fotos a apoyo y administración, y el caso no prueba al validador, el otro rol con cuenta interna: si se le abriera el acceso, nada fallaría (E7).
- **Qué hacer:**
  - A.2: agregar el cliente de validador, que debe ir a `/apoyo/entrar/` (texto en C-4).
- **¿Se descarta con certeza?:** Sí: E6 muestra que hoy se le rechazan las dos fotos y que `/media/` no las expone.

#### Caso AC3-005 · Robustez ante caracteres especiales o maliciosos

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`; ERROR antes.
- **Veredicto:** Sano.
- **Por qué:** Pasa de 8 a 7 consultas y de 0,178 a 0,155 MB en `72ac1e6`: abrir el registro cuesta menos. No tiene el pico de C-3 porque su primera petición está en Setup.
- **Observaciones de la prueba:** Solo inyecta código en las observaciones finales. La observación de un incumplimiento y las recomendaciones también son texto libre, y mostrarlas sin escapar no haría fallar ninguna prueba (E7).
- **Qué hacer:**
  - A.2: inyectar también en esos dos campos (texto en C-4).
- **¿Se descarta con certeza?:** Sí: E6 encontró los campos escapados en la página del registro.

### AC4: Registro asociado al bloque y no editable

#### Caso AC4-001 · Registro asociado al bloque

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`; ERROR antes.
- **Veredicto:** Sano.
- **Por qué:** De 27 a 36 consultas en `72ac1e6`: 9 escrituras más por el envío y las mismas 26 lecturas. La lista del día de US-14, que también se mide aquí, no cambió su costo en ningún commit.
- **Observaciones de la prueba:** La lista se abre en Ejecución porque el caso pide ver los dos bloques en ella.
- **Qué hacer:** Nada propio: la parte evitable es de R-1.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-002 · Segundo envío para el mismo bloque

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores (sin el campo `asistio`).
- **Veredicto:** Sano.
- **Por qué:** 34 consultas y 10 escrituras, las de un solo registro: los dos reenvíos no escriben nada. Memoria de pico de 0,63 MB, igual a la de un envío simple.
- **Observaciones de la prueba:** El envío simultáneo se simula en secuencia (ADR-G-12, aceptado). El reenvío no recibe ningún aviso (E9); que deba tenerlo depende de ADR-15-05, pendiente y ya registrado.
- **Qué hacer:** Nada propio: si ADR-15-05 elige el aviso, el caso lo afirma entonces.
- **¿Se descarta con certeza?:** Sí para la duplicación en secuencia. La concurrencia real no se reprodujo (límites del método).

#### Caso AC4-003 · Edición de un check-out enviado

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores (`NoReverseMatch` de `editar_checkout`).
- **Veredicto:** Sano.
- **Por qué:** 41 consultas en cinco peticiones, con solo 5 escrituras, las del cambio aceptado. La memoria no se mueve de 1,51 MB.
- **Observaciones de la prueba:** Edita a los 9 minutos y rechaza a los 10 minutos y 1 segundo. El límite exacto queda sin probar: con la edición cerrada justo a los 10 minutos, el test sigue pasando (E7).
- **Qué hacer:**
  - A.2: editar a los 10 minutos exactos en vez de a los 9 y actualizar la Nota (texto en C-4).
- **¿Se descarta con certeza?:** Sí: E6 muestra que a los 10 minutos exactos se acepta y un microsegundo después no.

#### Caso AC4-004 · Conservación del checklist respondido

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`; ERROR antes.
- **Veredicto:** Sano.
- **Por qué:** Baja de 8 a 7 consultas en `72ac1e6` y se queda ahí. El registro y el listado nuevo se crean en Setup, así que solo mide abrir el registro.
- **Observaciones de la prueba:** Ninguna: comprueba que la pregunta nueva no aparece y que las originales siguen.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

### AC5: Autor y fecha registrados automáticamente

#### Caso AC5-001 · Autor, fecha y hora del envío

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`; ERROR antes.
- **Veredicto:** Sano.
- **Por qué:** Es la medida más limpia de un envío: 12 consultas hasta `d7a12ff` y 22 desde `72ac1e6`, 1 lectura y 9 escrituras más. 17 de sus 29 valores son 22, así que la mediana ya es la nueva (C-2). El tiempo sube de 22 a 28 ms.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada propio: 8 de esas consultas desaparecen con R-1.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC5-002 · Autor y hora no falsificables

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`; ERROR antes.
- **Veredicto:** Sano.
- **Por qué:** Los campos falsos no agregan trabajo: 12 y después 22 consultas, y 0,63 MB de pico, lo mismo que un envío normal. El servidor los ignora.
- **Observaciones de la prueba:** Ninguna: envía otro autor y otra hora y comprueba los dos.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC5-003 · Autor y hora visibles en el registro

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores: la frase seguía con «. Versión N.» después de la hora.
- **Veredicto:** Sano.
- **Por qué:** 7 consultas para abrir el registro, constantes, y 0,18 MB de pico. El tramo FAILED es un cambio de formato que trajo US-20, no un defecto de ahora.
- **Observaciones de la prueba:** Ninguna: lo lee otra cuenta de apoyo, no quien lo registró.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

### AC6: Ausencia registrada como inasistencia

#### Caso AC6-001 · Ausencia registrada como inasistencia

- **Salud:** 0 (no tiene ningún commit PASSED).
- **Resultado:** Nunca pasa. Hasta `be6edc7` falla porque `inasistencias()` no existía; en `561bba1` y `d7a12ff`, porque faltaba el aviso. Desde `72ac1e6` (17 commits) falla siempre en `assert list(inasistencias) == [reserva]`, con la lista vacía.
- **Veredicto:** Defecto real (D-1).
- **Por qué:** El aviso «Inasistencia registrada» sale y la reserva no aparece entre las inasistencias. E1 lo reproduce fuera de pytest y la corrección de E2 lo hace pasar.
- **Observaciones de la prueba:** Comprueba el modelo y no lo que ve el solicitante, porque el texto está sin decidir (ADR-G-21). El guion «Leer las inasistencias de Rosa» está en Ejecución, pero la consulta es diferida y se ejecuta en Verificación. No altera las 21 consultas medidas.
- **Qué hacer:**
  - A.1 (D-1): la Observación QA sigue (Alta), con `de79529` como referencia y la indicación de usar `Exists` y no un `JOIN`.
  - A.2: mover el guion «Leer las inasistencias de Rosa» y su línea a Verificación, antes de la comprobación.
  - A.5: ADR-G-21, ya registrado: al cerrarse, el caso suma la etiqueta visible en Mis solicitudes.
- **¿Se descarta con certeza?:** No se descarta: ADR-G-05, aceptado, dice que esta ausencia cuenta.

#### Caso AC6-002 · Asistencia sin inasistencia

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores: faltaba `inasistencias()` y, en `561bba1` y `d7a12ff`, el campo `asistio`.
- **Veredicto:** Sano.
- **Por qué:** 22 consultas, las de un envío con asistencia; la cuenta de inasistencias se lee fuera de la Ejecución. Sin variación en 17 commits.
- **Observaciones de la prueba:** Mientras exista D-1, «Rosa no tiene inasistencias» no puede fallar por culpa del check-out. El caso igual sirve: falla si la corrección cuenta cualquier check-out (E2).
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí: el resultado es correcto hoy y el oráculo distingue una corrección mal hecha.

#### Caso AC6-003 · Inasistencia considerada para sancionar

- **Salud:** 0 (no tiene ningún commit PASSED).
- **Resultado:** Nunca pasa. Hasta `be6edc7`, Rosa no aparecía en la pestaña. Desde `561bba1`, cuando US-12 la creó, falla en `'0' == '1'`; la comparación es válida desde `72ac1e6`, cuando el check-out puede registrar la ausencia.
- **Veredicto:** Defecto real (D-1).
- **Por qué:** La columna «Inasistencias» usa el mismo criterio que `inasistencias()` y dice 0 para una persona con una ausencia registrada (E1). Mide 22 consultas, sin efecto en la salud porque nunca pasa.
- **Observaciones de la prueba:** Con SQLite falla antes, en `ArraySubquery`; la Nota ya lo advierte. La pestaña es de US-12 y no ha cambiado su costo aquí, así que no hace falta ningún ajuste.
- **Qué hacer:**
  - A.1 (D-1): la Observación QA sigue (Alta); actualizar la referencia a `de79529`.
- **¿Se descarta con certeza?:** No se descarta: el CSV, medido en PostgreSQL, falla en la aserción, y E2 la hace pasar.

#### Caso AC6-004 · Reserva de varios bloques con ausencia

- **Salud:** 0 (no tiene ningún commit PASSED).
- **Resultado:** Nunca pasa. Falla por funcionalidad inexistente hasta `d7a12ff` (`inasistencias()` y después `asistio`) y en `0 == 1` desde `72ac1e6`.
- **Veredicto:** Defecto real (D-1).
- **Por qué:** Se registran los dos check-outs de ausencia y la reserva cuenta 0 inasistencias en vez de 1. Es el único caso que distingue una corrección con `Exists` (1) de una con `JOIN` (2), como mostró E2.
- **Observaciones de la prueba:** Ninguna: el conteo por reserva está decidido en ADR-G-05.
- **Qué hacer:**
  - A.1 (D-1): la Observación QA sigue (Alta), con `de79529` como referencia; agregar que un `JOIN` contaría dos.
- **¿Se descarta con certeza?:** No se descarta: reproducido en E1 con dos bloques.

### AC7: Bloques sin check-out señalados como pendientes

#### Caso AC7-001 · Bloque pendiente para el personal de apoyo

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`; ERROR antes.
- **Veredicto:** Sano.
- **Por qué:** 7 consultas para la vista del día de US-14, sin ningún salto en 29 commits. Fuera de C-3, la memoria de pico pasa de 0,320 a 0,328 MB.
- **Observaciones de la prueba:** Es el único de los probados que ganaría historia antes de `0036d3b` con el import protegido (E10), sin efecto en su salud.
- **Qué hacer:** Nada. La Nota sobre la vista de US-14 sigue vigente y hoy no hace falta ningún ajuste.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC7-002 · Bloque pendiente para el administrador

- **Salud:** 0 (no tiene ningún commit PASSED).
- **Resultado:** Nunca pasa. Hasta `d7a12ff` falla con `NoReverseMatch` de `historial_checkout`; desde `72ac1e6` (17 commits), porque «Rosa Pérez» no aparece en ninguna de las dos páginas.
- **Veredicto:** Defecto real (D-2).
- **Por qué:** La Nota heredada dudaba si el caso buscaba en la vista equivocada. E3 recorrió 20 rutas del administrador y el pendiente no está en ninguna, así que AC7 no se cumple con cualquiera de las vistas que se elija.
- **Observaciones de la prueba:** El oráculo es amplio: acepta «Pendiente» en cualquiera de las dos páginas. Hay que ajustarlo a la fila del bloque cuando se decida la vista.
- **Qué hacer:**
  - A.1 (D-2): agregar Etiqueta QA (Alta) y Observación QA, y quitar la Nota `Posible falso positivo:`. La otra Nota, sobre la vista de US-14, se queda.
  - A.5: ADR-G-20, ya registrado: actualizar su texto (AC7-002 es un defecto real, no un posible falso positivo) y decidir la vista.
- **¿Se descarta con certeza?:** No se descarta: falta una funcionalidad que el criterio exige. Lo pendiente es dónde ponerla.

#### Caso AC7-003 · Fin del señalamiento al completar

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores (`NoReverseMatch` de `historial_checkout`).
- **Veredicto:** Sano.
- **Por qué:** 34 consultas: el envío, la vista del día y el historial. La memoria de pico deriva 10,6 KB en 17 commits, la mayor de la historia, y sigue dentro de la tolerancia.
- **Observaciones de la prueba:** La parte del personal de apoyo prueba el criterio completo. La del administrador solo ve que el check-out está en el historial: no puede probar el fin de un señalamiento que no existe (D-2).
- **Qué hacer:**
  - A.5: ADR-G-20, ya registrado, que lista este caso: al decidir la vista, el caso afirma que el bloque deja de estar pendiente también ahí.
- **¿Se descarta con certeza?:** Sí para el personal de apoyo; la parte del administrador depende de D-2.

#### Caso AC7-004 · Bloques que no requieren check-out

- **Salud:** 100.
- **Resultado:** PASSED en 27 commits, desde `da01bef` (#44). FAILED en `0036d3b` y `8d11c4c`: la reserva no confirmada decía «Hacer check-out».
- **Veredicto:** Sano.
- **Por qué:** 14 consultas para dos días de la vista. Es el único donde la herramienta elige bien la subida persistente: 12 KB en `e61af05` (#49, identidad visual), ajena a US-15 y sin efecto en el puntaje.
- **Observaciones de la prueba:** Ninguna: comprueba que las tres filas existen antes de afirmar que no se señalan.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

### AC8: Respaldo en el navegador ante cortes de conexión

#### Caso AC8-001 · Respuestas conservadas ante un corte de conexión

- **Salud:** 0. Con `sin_implementacion`, `S/IMPL`.
- **Resultado:** SKIPPED en los 29 commits desde `0036d3b`, sin ningún FAILED; ERROR antes.
- **Veredicto:** No implementado.
- **Por qué:** El código propio no usa `localStorage`, `sessionStorage`, `indexedDB` ni un `serviceWorker`: solo aparecen dentro de htmx, una biblioteca de terceros.
- **Observaciones de la prueba:** El guion no dice que la copia dura hasta el fin del día ni que excluye las fotos, que sí están en el criterio. Se completa al implementarlo, con la prueba de navegador de ADR-G-13.
- **Qué hacer:**
  - `sin_implementacion` en el campo 8. La Nota «Pendiente de implementación» sigue vigente.
- **¿Se descarta con certeza?:** Sí: la funcionalidad no existe.

#### Caso AC8-002 · Envío al recuperar la conexión

- **Salud:** 0. Con `sin_implementacion`, `S/IMPL`.
- **Resultado:** SKIPPED en 29 commits desde `0036d3b`, nunca FAILED; ERROR antes.
- **Veredicto:** No implementado.
- **Por qué:** Sin copia local no hay nada que enviar al volver la conexión. Además, un envío sin foto final se rechazaría hoy, porque AC3 la exige.
- **Observaciones de la prueba:** No dice cómo se completa la foto, que la copia no guarda: es el conflicto de ADR-15-05, pendiente y ya registrado.
- **Qué hacer:**
  - `sin_implementacion` en el campo 8.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC8-003 · Limpieza de la copia local tras el envío

- **Salud:** 0. Con `sin_implementacion`, `S/IMPL`.
- **Resultado:** SKIPPED en 29 commits desde `0036d3b`; su `skip` nunca se levantó. ERROR antes.
- **Veredicto:** No implementado.
- **Por qué:** `reporte.js`, el único JavaScript propio del check-out, no guarda nada en el navegador, así que no hay copia que borrar.
- **Observaciones de la prueba:** Ninguna: no depende de una decisión pendiente.
- **Qué hacer:**
  - `sin_implementacion` en el campo 8.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC8-004 · Envío diferido de un bloque ya registrado

- **Salud:** 0. Con `sin_implementacion`, `S/IMPL`.
- **Resultado:** SKIPPED en 29 commits desde `0036d3b`, sin ninguna fila FAILED; ERROR antes.
- **Veredicto:** No implementado.
- **Por qué:** No hay envío diferido. La mitad del servidor sí existe y la prueba AC4-002; lo que falta es informar el rechazo, y E9 muestra que hoy el segundo envío no recibe ningún aviso.
- **Observaciones de la prueba:** El aviso que debe mostrar depende de ADR-15-05, pendiente y ya registrado.
- **Qué hacer:**
  - `sin_implementacion` en el campo 8.
- **¿Se descarta con certeza?:** Sí.

---

## 7. Salud global recalculada

Calculada con la reimplementación M1 sobre el mismo CSV:

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (sin correcciones) | 34 | 76 |
| Reproducción M1 | 34 | 76,47: igual en los 34 tests; el informe redondea |
| Previsión tras el consumo: `sin_implementacion` en AC8-001 a AC8-004 | 30 | **86,67** |
| Sin C-1, C-2 y C-3 | 30 | **86,67**: ninguna baja un puntaje, así que quitarlas no cambia nada |

Los cuatro ceros que quedan son defectos y no se excluyen. Con D-1 corregido la salud sería 96,67, y con D-1 y D-2, 100, si los tests corregidos quedan en 100.

Tests que siguen bajo 100 en el último escenario:

| Test | Salud | Causa restante |
| --- | --- | --- |
| AC6-001 | 0 | D-1, defecto real |
| AC6-003 | 0 | D-1, defecto real |
| AC6-004 | 0 | D-1, defecto real |
| AC7-002 | 0 | D-2, defecto real |

**Lo que esto dice de la herramienta.**

- B: evidencia para P-1 (un test de control vacío por commit). El pico de C-3 mide lo mismo en tests distintos y desaparece cuando el Setup ya hizo una petición. Un test de control lo mostraría como parte del proceso y no de la historia.
- B: `escalonPersistenteDe` informa en seis tests una subida de 1876 KB que se revirtió dos commits después. Debería medir lo que persiste, como proponen las conclusiones de US-05.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Destino | Prioridad |
| --- | --- | --- | --- | --- | --- |
| 1 | Contar como inasistencia la ausencia marcada en el check-out, una vez por reserva | Observaciones QA de AC6-001, AC6-003 y AC6-004; `src/solicitudes/models.py`, `inasistencias` y `estado_clave`; `docs/uso.md` | D-1 | A.1 | Alta |
| 2 | Señalar al administrador los bloques sin check-out | Etiqueta y Observación QA nuevas en AC7-002, sin su Nota `Posible falso positivo:`; `src/uso/views.py` | D-2 | A.1 | Alta |
| 3 | Decidir en qué vista los ve y actualizar el texto del ADR | `docs/adr/adr-general.md`, ADR-G-20 | D-2; oráculos de AC7-002 y AC7-003 | A.5 | Alta |
| 4 | Etiqueta `sin_implementacion` | `us-15-checkout-de-constancia.md`, AC8-001 a AC8-004 | Cuatro ceros que no miden código | `sin_implementacion` | Alta |
| 5 | Decidir la etiqueta de la inasistencia en Mis solicitudes | `docs/adr/adr-general.md`, ADR-G-21 | D-1; oráculo visible de AC6-001 | A.5 | Media |
| 6 | Ampliar cinco casos con los escenarios sin cubrir | `us-15-checkout-de-constancia.md` y su `.py`: AC2-005, AC3-002, AC3-004, AC3-005 y AC4-003 | C-4 | A.2 | Media |
| 7 | Mensajes de error propios para las observaciones y las fotos | Observación QA de AC3-001; `src/uso/checkout/forms.py` | D-3 | A.1 | Baja |
| 8 | Guardar las respuestas con `bulk_create` | Observación QA de AC2-001; `src/uso/checkout/services.py`, `guardar_reporte` | R-1 | A.1 | Baja |
| 9 | Mover «Leer las inasistencias de Rosa» a Verificación | `us-15-checkout-de-constancia.md` y su `.py`, AC6-001 | Fase mal ubicada | A.2 | Baja |
| 10 | Citar ADR-G-15 en vez de ADR-15-04 | `us-15-checkout-de-constancia.md`, Nota de AC1-002 | C-5 | A.4 | Baja |
| 11 | Corregir que US-09, US-10 y US-12 no tienen documento de casos | `docs/adr/adr-general.md`, ADR-G-05 y ADR-G-21 | C-5 | A.5 | Baja |
| 12 | Evidencia del pico de memoria para P-1 y para `escalonPersistenteDe` | `../qa-metricas/docs/pendientes-calculo-de-salud.md` | C-3 | B | Baja |

---

## 9. Referencias

- Ciclo QA: `docs/tests/qa-1-escribir-casos-de-prueba.md` (6.3, 7.2, 7.3, 8.4 a 8.6), `docs/tests/qa-2-medir-y-generar-el-informe.md` (2.2, 5.5), `docs/tests/qa-3-escribir-el-informe-de-conclusiones.md` (secciones 6 a 13), `docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`, `docs/tests/qa-5-trabajo-entre-ciclos.md` (5.1, 5.3).
- ADR: `docs/adr/adr-us-15-checkout-de-constancia.md` (ADR-15-01, ADR-15-02, ADR-15-03, ADR-15-05); `docs/adr/adr-general.md` (ADR-G-05, ADR-G-12, ADR-G-13, ADR-G-14, ADR-G-15, ADR-G-20, ADR-G-21).
- Conclusiones hermanas en `de79529` que describen el pico de C-3: `informe_us-01_de79529_conclusiones.md` (C-3), `informe_us-04_de79529_conclusiones.md` (C-7), `informe_us-05_de79529_conclusiones.md` (C-6), `informe_us-07_de79529_conclusiones.md` (C-5) e `informe_us-12_de79529_conclusiones.md` (C-4).
- Commits de `main` citados: `e940d8f` (inicio del repositorio), `ca284f5` (#10, US-14 bloques de apoyo), `2865189` (#42, US-10), `0036d3b` («Primer borrador» del editor de check-out, sin número de PR en su título), `8d11c4c` (#43, jornada por semana), `da01bef` (#44, US-03 recordatorio), `e61af05` (#49, identidad visual), `be6edc7` (#52, cierre de sesión del panel), `561bba1` (#53, US-12), `d7a12ff` (#54, US-02 publicar a solicitantes), `72ac1e6` (#50, US-20 formulario de check-out), `50acfac` (#59, redacción del despliegue), `eed76db` (#64, servidor compartido), `d9c19fc` (#66, casos de prueba), `de79529` (#70, diagramas al día).
- Herramienta: `../qa-metricas/src/domain.js` (`analyze`, `scoreMetric`, `escalonPersistenteDe`), `../qa-metricas/config.json`, `../qa-metricas/docs/pendientes-calculo-de-salud.md` (P-1).
