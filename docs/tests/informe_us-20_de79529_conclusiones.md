# Conclusiones del cruce: informe US-20 (de79529) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-24 |
| Rama | `fix/casos-prueba` (sobre `main` en `de79529`) |
| Informe analizado | `docs/tests/informe_us-20_de79529.md` (21 tests, 66 commits, salud global 99/100, 0 excluidos por etiqueta) |
| Datos crudos | `docs/tests/1-us-20.csv` (5720 filas más el encabezado, 20 columnas) |
| Casos documentados | `docs/tests/us-20-modificar-el-formulario-de-check-out.md` |
| Implementación de las pruebas | `src/uso/tests/test_formulario_de_checkout.py`, con `src/conftest.py` (fixture `fases`) y `src/utiles_pruebas.py` |
| Código revisado (solo lectura) | `src/uso/checkout/views.py` (`checkout`, `buscar`, `editor_checkout`), `src/uso/checkout/forms.py` (`validar_secciones`, `identificador`, `CheckoutForm`), `src/uso/checkout/services.py` (`guardar_reporte`), `src/uso/checkout/models.py`; `src/agenda/models.py` (`Bloque`); `src/oev/urls.py`; plantillas `reporte.html` y `editor.html`; `src/uso/static/uso/checkout/editor.js`; `docs/uso.md` |
| Motor de salud revisado | `../qa-metricas`: `src/domain.js` y `config.json` |
| Heredado del ciclo anterior | 0 Observaciones QA; 0 Notas `Ajuste de salud:`, 0 `Posible falso positivo:`, 0 `Costo explicado:`, 0 `Depende de ADR` |
| Supuestos | (1) `de79529` es el último commit del informe, del CSV y de `main`, y el único informe de la herramienta para US-20. (2) Las reproducciones usan SQLite (`DB_ENGINE=sqlite3`) en una copia del scratchpad. (3) El criterio AC4 («deberá subirse una imagen») obliga siempre que se presenta el formulario, sin importar qué ítems publique el administrador; por eso D-1 es un defecto. (4) La inasistencia sin imagen no se clasifica como defecto: la Nota de AC4-003 la deja a un ADR que todavía no existe (C-7). (5) `../qa-metricas/config.json` tiene cambios locales sin commit; M1 usa el archivo tal como está y reproduce el informe |

Este documento es la única salida del pipeline 3. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta: cada hallazgo lleva su destino y lo aplica el pipeline 4 (`docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`).

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-7)
5. Defectos reales (D-1 y D-2) y observaciones reales menores (R-1)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-20? Un **falso positivo de salud** es una métrica baja que no se debe a US-20: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Los veredictos y los destinos son los del pipeline 3 del ciclo QA (`docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, sección 10). Cada punto de «Qué hacer» empieza con su destino: A.1 Observación QA, A.2 corrección por código, A.3 `posible_falso_positivo`, A.4 Nota y ajuste de salud, A.5 ADR, A.6 informe rezagado, B pendientes de la herramienta.

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n, con su tipo: FP, X, V, documental u operativo) y cada test las cita. Los defectos reales son D-n y las observaciones reales menores R-n (sección 5).

---

## 2. Resumen

1. **De los 21 tests, 16 están sanos, 3 tienen un defecto real, 1 tiene una baja de salud ajena a US-20 y 1 es un posible falso positivo del resultado.** Defecto real: AC4-003 (D-1), AC3-005 (D-2) y AC3-002 (R-1). Resultado real, salud FP: AC1-002. Posible FP del resultado: AC2-002. No hay tests «No implementado» ni «Resultado real, costo necesario».
2. **Hay dos defectos reales, uno Medio y uno Bajo, y una observación real menor; los tres se confirmaron fuera de pytest.** D-1 (Media): un ítem con el identificador `final` anula la foto obligatoria de la sala (E2). D-2 (Baja): después del aviso de que el listado cambió, reenviar la página se rechaza siempre (E3). R-1 (Baja): cada envío inserta las respuestas de a una (E4).
3. **La única baja de salud es la de AC1-002 (89), y no es una regresión de US-20.** La causa `7770bef` (#65, áreas por bloque de US-05), que agregó una consulta a la pestaña Bloques. La prueba la mide porque llega a la sección pasando por esa pestaña (C-2). Los otros 20 tests tienen 100.
4. **La salud global es 99/100 en la herramienta, 99,47 en la reproducción M1, 99,47 prevista tras el consumo y 100 sin artefactos demostrables.** La previsión no cambia porque C-2 se corrige en la prueba (A.2) y eso se mide en el ciclo siguiente.
5. **Hay un posible falso positivo del resultado, AC2-002, y tres tests sanos dejan escenarios sin cubrir.** AC2-002 busca palabras en `editor.js`: tres cambios que anulan la confirmación lo dejan pasar (C-6). Hoy el pop-up funciona (E8). Otros seis cambios que rompen reglas de US-20 pasan inadvertidos, y las ampliaciones de AC1-004, AC1-005 y AC3-006 los detectan (C-5).
6. **No hay nada heredado que resolver.** La historia no tiene Observaciones QA ni Notas del QA. Su única etiqueta, `sin_db` en AC1-007, es correcta: el test hace 0 consultas en los 29 commits en que pasa.
7. **No hay riesgos operativos.** El CSV no tiene filas ajenas a la primera línea de `main` (0 de 5720). La huella de integridad (294 archivos) se comprobó al cerrar con `sha256sum -c`, sin diferencias.

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación en Python del cálculo de salud de `domain.js` con `config.json` | Reproduce los 21 puntajes y la global: 99,47. Solo AC1-002 baja de 100: 88,9, que el informe redondea a 89. Con ella se calcularon los escenarios de la sección 7 |
| M2 | Serie por commit de cada métrica y commit de cada salto (script 12.1); filas ajenas (12.3) | Dos commits cambian consultas: `72ac1e6` (#50, US-20) en AC1-006, AC3-001 y AC3-002, y `7770bef` (#65, US-05) en AC1-002. Pico de memoria transitorio en `561bba1` y `d7a12ff` (C-4). 0 filas ajenas |
| M3 | Tramos de resultado por commit con su mensaje (script 12.2) | Ningún test pasa en los 37 commits anteriores a `0036d3b` (C-1). Desde `0036d3b` (29 commits) pasan 12 tests; desde `2aa7fc9` (21 commits), AC1-002; desde `72ac1e6` (17 commits), los otros 8. Ninguno falla después de su primer PASSED |
| M4 | Ruido de memoria sobre código idéntico: `50acfac`, `eed76db` y `d9c19fc` frente al commit anterior | 63 pares. Pico: mediana 0,24 KB, p90 1,13, máximo 2,16. Final: mediana 0,28 KB, p90 1,05, máximo 1,94. Todo bajo el piso de 8 KB |
| M5 | Lectura completa de los 21 casos, sus funciones, `conftest.py`, `utiles_pruebas.py`, el código de `main` y los ADR | Script de trazabilidad: 21 casos, 0 problemas. Un paso de navegación medido en Ejecución (C-2), un oráculo débil (C-6) y escenarios sin cubrir (C-5) |
| E0 | Consultas de la Ejecución de cada test en la copia | Iguales a las del CSV en los 21 tests. SQLite suma al menos una duplicada más, porque no agrega `FOR UPDATE` a la segunda lectura |
| E1 | Consultas y memoria de cada petición de AC1-002 en `eed76db` y en `7770bef`; después, el test con la corrección de C-2 en los dos commits | `/configuracion/`, que redirige a `/configuracion/bloques/`: 6 → 7 consultas y pico de 301 a 369 KB. `/configuracion/checkout/`: 4 consultas en ambos, 108 y 107 KB. Con la corrección, el test completo hace 4 consultas en los dos commits, con pico de 0,142 y 0,143 MB. Confirma C-2 |
| E2 | Publicar desde el editor un ítem con id `final` y enviar el check-out sin foto; control con el id `camara` | Se publica (`302`). La página del check-out trae dos campos `foto_final`, ninguno obligatorio, ambos rotulados «Foto de integridad:». El envío sin foto responde `302`, registra el check-out con `foto_final` vacío y su página dice «Este reporte anterior no tiene fotografía final registrada.». Con `camara` responde `200` y no registra nada. Confirma D-1 |
| E3 | Abrir el check-out, publicar otra versión, enviar, y reenviar tres veces lo que la página muestra | La página del aviso ya muestra el ítem nuevo, con «Este campo es obligatorio.», pero conserva la revisión vieja (2, cuando la vigente es 3). Los tres reenvíos completos responden `200` y no registran nada. Al abrir de nuevo el check-out con «Cambiar asistencia», el envío responde `302` y se registra. Confirma D-2 |
| E4 | Un envío completo con 1, 3, 9 y 20 ítems | 14, 16, 22 y 33 consultas: una más por ítem. Confirma R-1 y coincide con E5 de las conclusiones de US-15 |
| E5 | Entradas límite del editor: `[]`, textos en espacios, títulos vacíos, ids repetidos, 500 y 501 caracteres, 30 y 31 preguntas, JSON inválido | Todas correctas: 500 caracteres y 30 preguntas se guardan; lo demás responde `200` con su error y no cambia el listado |
| E6 | Editor y vista previa, con GET y POST, sin sesión y como apoyo, solicitante y validador | Los cuatro clientes reciben `302` a `/configuracion/entrar/?next=…` y la revisión no cambia |
| E7 | Título de sección e ítem con `<script>` en el listado, el editor, la vista previa, el registro, las incidencias y la edición | Siempre escapados |
| E8 | `editor.js` ejecutado en Node con un DOM mínimo | «Publicar listado» abre el pop-up sin enviar; «Seguir editando» no envía; «Guardar y publicar» envía una vez, con la edición; publicar de nuevo vuelve a preguntar; la vista previa se envía sin preguntar. Todo correcto |
| E9 | Cambios introducidos en el código de la copia (mutantes), con las suites de US-20 y US-15 | La suite de US-20 detecta seis: la revisión no aumenta, el autor no se guarda, el choque de versión se ignora, el check-out acepta una versión vieja, la foto final es opcional y la hora de salida es opcional. Sobreviven a las dos suites los seis de C-5, los tres de C-6 y el del título de sección sin validar |
| E10 | Las ampliaciones de C-5 y la corrección de C-2 aplicadas en la copia | Los 21 tests siguen pasando y los seis mutantes de C-5 se detectan. El caso nuevo AC4-004 falla con el código actual y pasa al rechazar el id `final`. Los cuatro tests cambiados pasan también en `be6edc7`, `d7a12ff` y `72ac1e6` |
| E11 | Inasistencia con el listado reducido; cambio del listado después de un registro | La inasistencia responde `302` y guarda `asistio=False`, sin foto ni observaciones (C-7). Cambiar el listado no altera los check-outs ya registrados |
| E12 | La suite con el reloj de las pruebas expresado en UTC | 21 passed. A las 15:00 el día es el mismo en las dos zonas: la observación de las conclusiones de US-14 sobre el reloj no exige cambios en US-20 |
| E13 | Memoria de AC3-002 en `d7a12ff` y en `be6edc7` con SQLite | 556 y 558 KB: el pico de C-4 no aparece. Su causa no se identificó |
| P1 | La suite de US-20 en la copia, 3 veces, con `DB_ENGINE=sqlite3` | 21 passed las 3 veces, de 3,8 a 4,8 s. Coincide con la última columna del informe |

**Límites del método.**

- Las reproducciones usan SQLite y la herramienta PostgreSQL. Las consultas coinciden (E0), pero no se comparan tiempos ni memoria entre motores.
- No hay navegador en el equipo. E8 ejecuta el script real, pero con un DOM mínimo: no comprueba cómo se ve el pop-up ni el foco. Tampoco se probó qué hace un navegador al recargar la página del aviso de D-2.
- `select_for_update` no bloquea en SQLite. El guardado simultáneo de dos administradores no se reprodujo: AC1-006 lo prueba en secuencia, como acepta ADR-G-12.
- Un ítem con un carácter nulo (`\x00`) pasa la validación y se guarda en SQLite. PostgreSQL no admite ese carácter en `jsonb`, así que ahí podría fallar de otra forma. No se reprodujo y no se clasifica como defecto.
- E9 prueba cambios elegidos al leer el código. No es una medida completa de la cobertura.

---

## 4. Causas transversales

### C-1. Commits anteriores al check-out (FP)

**Qué pasa.** En los 37 commits anteriores a `0036d3b` el check-out no existe y los 21 tests quedan en ERROR o FAILED por lo que falta: `oev.settings` en `e940d8f` y `f357707`, y después el modelo `Rol`, `solicitudes.models`, la ruta `panel_checkout` o `uso.checkout.models`. Desde `0036d3b`, nueve tests siguen en FAILED hasta que llega la funcionalidad que prueban.

**Tests afectados.** Los 21 hasta `0036d3b`. Después, AC1-002 hasta `2aa7fc9` (#51), y AC2-001, AC2-002, AC4-001 a AC4-003 y AC5-001 a AC5-003 hasta `72ac1e6` (#50).

**Evidencia.** M3. En el segundo tramo los mensajes son los de una funcionalidad ausente: «no entrega un pop-up», «Se aceptó un check-out sin la imagen», «La inasistencia no se registró».

**Cómo comprobarlo.** Script 12.2 sobre AC4-003 y `git show 2865189:src/uso/checkout/models.py`, que no existe.

**Destino.** Nada. Las filas ERROR y FAILED no entran en la salud de un test que pasa, y los tramos describen bien cuándo llegó cada parte.

### C-2. La pestaña Bloques medida dentro de la Ejecución (X)

**Qué pasa.** AC1-002 abre `/configuracion/`, que redirige a `/configuracion/bloques/`, y desde ahí sigue el enlace «Check-out». Las dos páginas se miden en la Ejecución. `7770bef` (#65, US-05) agregó `prefetch_related("areas")` a los bloques (`src/agenda/models.py`, líneas 301 y 316): una consulta más y unos 70 KB, todo en la pestaña Bloques.

**Tests afectados.** AC1-002.

**Evidencia.** En el CSV las consultas pasan de 10 a 11 en `7770bef`, el pico sube 95 KB, hasta 0,714 MB, y la memoria final sube 29 KB. E1 muestra que la sección de check-out no cambió: 4 consultas antes y después.

**Cómo comprobarlo.** Script 12.1 sobre AC1-002 y `git show --stat 7770bef`, que no toca `src/uso/checkout/`.

**Destino.** A.2 en AC1-002, igual en el `.md` y en el `.py`. El criterio pide que la sección sea navegable, no que se mida la pestaña Bloques:

- Setup, guion nuevo al final: «El administrador abrió el panel de administración en `/configuracion/` y localizó el enlace `"Check-out"` de su navegación.»
- Ejecución, único guion: «Seguir el enlace `"Check-out"` de la navegación del panel.»
- La Verificación no cambia: el enlace se sigue comprobando. En el `.py`, si el enlace no existe, el Setup debe dejarlo en `None` y no fallar, para que lo informe la aserción.

Sin ajuste de salud: lo que A.2 corrige no se descuenta.

### C-3. El escalón de `72ac1e6` absorbido por la mediana (V)

**Qué pasa.** `72ac1e6` (#50) reescribió el check-out para cumplir US-20. Tres tests que ya pasaban cambian ahí sus consultas. Los 8 que empiezan a pasar en ese commit comparan el código nuevo consigo mismo, así que su 100 es «por construcción».

**Tests afectados.** Con cambio en las consultas: AC3-002 (19 → 23), AC3-001 (19 → 18) y AC1-006 (6 → 5). Con la serie desde `72ac1e6`: AC2-001, AC2-002, AC4-001 a AC4-003 y AC5-001 a AC5-003.

**Evidencia.** M2. En AC3-002, las 4 consultas de más son 3 `INSERT`, uno por ítem, y 1 lectura. De los 29 commits con PASSED, 17 son posteriores: la mediana ya es el valor nuevo.

**Cómo comprobarlo.** Script 12.1 sobre AC3-002: el único salto es +4 en `72ac1e6`.

**Destino.** Nada en la salud: el costo es de la propia historia. La parte evitable va en R-1 (A.1).

### C-4. Pico de memoria de 1,8 MB en `561bba1` y `d7a12ff` (FP)

**Qué pasa.** La memoria de pico sube entre 1877 y 1881 KB en `561bba1` (#53, US-12), sigue así en `d7a12ff` (#54, US-02) y vuelve en `72ac1e6`. Ninguno de los dos primeros trata del check-out.

**Tests afectados.** AC3-002, AC3-003, AC3-004 y AC3-005: los cuatro que ya pasaban en esos commits y envían el check-out con una foto. No lo tienen AC3-001 ni AC3-006, que solo abren el listado, ni los de AC1.

**Evidencia.** M2 y E13. Ningún puntaje cambia, pero `escalonPersistenteDe` señala `561bba1` como subida persistente en los cuatro, aunque se revirtió dos commits después. AC3-005 tiene el pico aunque su Setup ya hizo una petición: eso contradice la explicación de las conclusiones de US-15 (C-3), que lo atribuye a la primera petición del test. En US-20 lo que tienen en común es la foto enviada.

**Cómo comprobarlo.** Script 12.1 sobre AC3-005 (con pico) y sobre AC3-006 (sin él).

**Destino.** B: evidencia para P-1 (test de control) y para que `escalonPersistenteDe` mida lo que persiste. Sin A.4: ningún puntaje baja.

### C-5. Escenarios del criterio que ningún caso cubre (FP del resultado)

**Qué pasa.** Seis cambios que rompen una regla de US-20 pasan las suites de US-20 y de US-15. El código actual es correcto en los seis puntos (E5, E6 y E7): no son defectos, pero si alguien los rompe ninguna prueba avisa. Además, ningún caso prueba la foto obligatoria con un ítem de id `final`, que es D-1.

| Mutante | Regla que rompe | Caso que lo detectaría |
| --- | --- | --- |
| Se acepta un ítem con el texto en espacios | AC1-004: ítem sin texto | AC1-004 |
| Se aceptan ítems con el identificador repetido | AC1: los ítems guardados se reflejan | AC1-004 |
| Un validador puede gestionar el formulario | AC1-005: solo el administrador | AC1-005 |
| El título de la sección sale sin escapar en el check-out | AC3-006: código HTML como texto | AC3-006 |
| El texto del ítem sale sin escapar en el registro | AC3-006 | AC3-006 |
| El título de la sección sale sin escapar en el registro | AC3-006 | AC3-006 |

**Tests afectados.** AC1-004, AC1-005 y AC3-006. Su resultado es verdadero: falta alcance.

**Evidencia.** E9 y E10.

**Cómo comprobarlo.** Quitar en una copia la revisión de identificadores repetidos de `src/uso/checkout/forms.py` (línea 33) y ejecutar la suite: sigue en 21 passed.

**Destino.** A.2, con el mismo texto en el `.md` y en el `.py`:

- **AC1-004.** Ejecución, dos guiones nuevos: «Guardar un formulario con la sección `"Revisión de la sala"` y un único ítem con el texto `"   "`, solo espacios.» y «Guardar un formulario con dos ítems que comparten el mismo identificador.» Verificación, tras el segundo guardado: «El tercer guardado no redirige: responde `200 OK` con el error `"Completa los títulos y preguntas (máximo 500 caracteres)."`.» y «El cuarto guardado no redirige: responde `200 OK` con el error `"Las secciones y preguntas deben tener identificadores únicos válidos."`.» De forma opcional, un quinto guardado con el título de sección vacío cubre el otro mutante que sobrevive (E9).
- **AC1-005.** Setup, guion nuevo: «Un validador con la sesión iniciada en un cuarto cliente HTTP.» En Ejecución y Teardown, «tres clientes» pasa a «cuatro clientes». Verificación: «Con el personal de apoyo, el solicitante y el validador, ninguna de las peticiones muestra la sección ni guarda el formulario.»
- **AC3-006.** Setup: la sección del formulario se titula `"<script>alert('x')</script>Sala"`, y guion nuevo «Archivos subidos en una carpeta temporal.» Ejecución, guion nuevo: «Enviar el check-out completo con `"si"` en el ítem y abrir su registro.» Verificación: «Ni el listado ni el registro contienen la etiqueta `<script>alert('x')</script>` sin escapar.» y «Los dos muestran escapados el título de la sección y el texto del ítem.» El Teardown elimina también el check-out y los archivos temporales.
- **Caso nuevo AC4-004**, firma `test_ac4_004_item_con_identificador_de_la_foto_final`. En los criterios: «Ítem con el identificador de la foto final (impedir que un ítem publicado por el administrador reemplace el campo de la imagen de la sala y permita registrar el check-out sin ella)». Setup: el reloj, el personal de apoyo, la reserva y la carpeta temporal de AC4-001; un formulario vigente con el ítem `"¿La cámara nueva quedó en su estuche?"` (identificador `camara`); «El administrador envió después desde `/configuracion/checkout/` un formulario con el ítem `"¿Se apagó la luz?"` e identificador `final`.»; «El personal de apoyo abrió el check-out del bloque.» Ejecución: «Enviar el check-out con asistencia, `"si"` en los ítems, la hora de salida y las observaciones, sin la foto de la sala.» Verificación: «Responde `200 OK`.», «La foto de la sala (`foto_final`) muestra el error `"Este campo es obligatorio."`.» y «No se registra el check-out.» El Setup no comprueba si el editor aceptó el ítem: así el caso no depende de cuál de las dos correcciones de D-1 se elija (se probó con la primera). Fallará hasta que D-1 se corrija; su Nota debe remitir a la Observación QA de AC4-003.

### C-6. AC2-002 comprueba palabras del script, no la confirmación (FP del resultado)

**Qué pasa.** AC2-002 busca `preventDefault`, `showModal` y `requestSubmit` en el texto de `editor.js`. Tres cambios que anulan AC2 conservan esas palabras y pasan: publicar sin preguntar, que «Seguir editando» publique y que «Guardar y publicar» no haga nada.

**Tests afectados.** AC2-002. AC1-002 y AC2-001 también dependen del navegador, pero solo afirman lo que entrega el servidor.

**Evidencia.** E9 (los tres mutantes sobreviven) y E8 (el script actual cumple AC2).

**Cómo comprobarlo.** En una copia, cambiar en `editor.js` la línea `if (publicacionConfirmada) return;` por `return;` y ejecutar AC2-002: pasa, aunque el listado se publica sin preguntar.

**Destino.** A.5: agregar US-20 AC1 y AC2 a los criterios de ADR-G-13, y AC1-002, AC2-001 y AC2-002 a sus casos afectados, con esta evidencia. ADR-G-13 ya acepta este límite, pero solo enumera US-01, US-07, US-14 y US-15. Sin A.3: E8 muestra que hoy el resultado es verdadero.

### C-7. Decisiones sin registrar en los ADR (documental)

**Qué pasa.** Tres puntos de US-20 no están donde deberían:

1. La Nota de AC1-006 se apoya en ADR-G-12 (acciones en secuencia), que no menciona US-20.
2. La Nota de AC4-003 dice que exigir la imagen también en una inasistencia «es una decisión para un ADR». Ese ADR no existe. Hoy la inasistencia se registra sin imagen ni observaciones (E11).
3. El código exige observaciones finales de al menos 10 caracteres. AC4 solo pide que la sección exista, y la Nota de AC4-003 lo reconoce.

**Tests afectados.** AC1-006, AC4-003 y AC5-002.

**Evidencia.** `docs/adr/adr-general.md` (ADR-G-12) y E11. ADR-15-02 trata la evidencia de US-15, pero no la inasistencia.

**Cómo comprobarlo.** `grep -n 'US-20' docs/adr/adr-general.md`.

**Destino.** A.5, en dos puntos. Agregar US-20 AC1 y el caso AC1-006 a ADR-G-12. Abrir un ADR general, con el siguiente número libre, para US-20 AC4 y AC5 y US-15 AC3: si la inasistencia exige imagen y observaciones de la sala, y si las observaciones finales son obligatorias con un mínimo de 10 caracteres. Propuesta de QA: mantener lo que hace hoy el sistema en los dos puntos, que es lo que describe `docs/uso.md` (líneas 895 y 898).

---

## 5. Defectos reales y observaciones reales menores

### D-1. Un ítem con el identificador `final` anula la foto obligatoria de la sala (Media). Caso AC4-003

**Qué pasa.** Si el listado publicado tiene un ítem con id `final`, el check-out se registra sin la imagen de la sala. AC4 la define como no modificable por el administrador. La página muestra dos campos de foto con el mismo nombre y ninguno es obligatorio. Ocurre desde `72ac1e6` (#50), que creó la foto final, hasta `de79529`.

**Causa.** En `src/uso/checkout/forms.py`, `CheckoutForm` define `foto_final` como obligatorio (línea 76) y después crea un campo `foto_<id>` por ítem (línea 92). Con el id `final`, el segundo reemplaza al primero. `identificador` (líneas 32 a 36) acepta ese id. Es el único campo fijo que puede chocar.

**Reproducción.** E2, y el caso nuevo de E10, que falla con el código actual.

**Corrección.** Rechazar `final` en `identificador`, con el mismo error de los identificadores no válidos. Como alternativa, dar a las fotos de los ítems un prefijo que no pueda coincidir con un campo fijo. La primera es más corta y se probó en la copia: 22 passed. Si ya hubiera un listado publicado con ese id, habría que cambiarlo.

**Impacto.** El editor visual genera ids `id_…`, así que no ocurre en el uso normal. Hace falta escribir el id a mano, en el editor JSON que la página ofrece sin JavaScript o en un envío manipulado por un administrador. Cuando ocurre, todos los check-outs de ese listado se pueden registrar sin la imagen y nadie recibe un aviso.

**Destino.** A.1 (Media): Etiqueta y Observación QA en AC4-003. A.2: caso nuevo AC4-004 (C-5).

### D-2. Tras el aviso de cambio de listado, reenviar se rechaza siempre (Baja). Caso AC3-005

**Qué pasa.** Si el administrador publica una versión nueva mientras el personal de apoyo responde, el envío se rechaza con «El listado cambió mientras respondías. Recarga la página para revisar la versión vigente.» Esa parte es correcta. Pero la página ya muestra el ítem nuevo como si se pudiera completar ahí, y cada reenvío, aunque esté completo, recibe el mismo rechazo. El rechazo existe desde `0036d3b`; el reenvío se probó en `de79529`.

**Causa.** `checkout` (`src/uso/checkout/views.py`) arma la página del error con los ítems de la versión vigente, pero el campo oculto `revision` conserva el valor enviado. `CheckoutForm.clean` (`forms.py`, línea 109) lo vuelve a comparar con la vigente y lo rechaza.

**Reproducción.** E3.

**Corrección.** Junto al aviso, agregar en `reporte.html` un enlace que abra de nuevo el check-out con la versión vigente. No conviene actualizar la revisión en silencio: el personal de apoyo podría enviar sin notar qué cambió.

**Impacto.** No se pierde ni se registra nada incorrecto. Quien no sigue el texto del aviso puede completar el listado y volver a subir las fotos varias veces sin resultado. La salida que hoy funciona es «Cambiar asistencia», que no lo dice. Solo ocurre si el listado cambia con un check-out abierto.

**Destino.** A.1 (Baja): Etiqueta y Observación QA en AC3-005.

### R-1. Cada envío inserta las respuestas de a una (Baja). Caso AC3-002

**Qué pasa.** Un envío completo hace una consulta más por cada ítem: 14 con 1 ítem, 16 con 3, 22 con 9 y 33 con 20. En US-20 el listado lo hace crecer el administrador. Ocurre desde `72ac1e6` (#50), donde AC3-002 pasó de 19 a 23 consultas.

**Causa.** `guardar_reporte` (`src/uso/checkout/services.py`, línea 56) hace un `RespuestaCheckout.objects.create` por pregunta.

**Reproducción.** E4.

**Corrección.** Usar `bulk_create`. Las conclusiones de US-15 (E5) midieron que el envío queda en 14 consultas con cualquier cantidad de ítems.

**Impacto.** Bajo: el listado tiene pocas preguntas y cada bloque se envía una vez. Es el mismo hallazgo que R-1 de US-15 y se corrige una sola vez.

**Destino.** A.1 (Baja): Etiqueta y Observación QA breve en AC3-002, que remita a la de US-15 AC2-001.

---

## 6. Análisis test por test

### AC1: Sección de gestión del formulario de check-out

#### Caso AC1-001 · Modificar el formulario vigente

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`. Antes, ERROR o FAILED (C-1).
- **Veredicto:** Sano.
- **Por qué:** Un guardado hace 6 consultas (5 lecturas y 1 escritura) y usa 0,406 MB en los 29 commits. La reescritura de `72ac1e6` no lo cambió.
- **Observaciones de la prueba:** Compara los ítems exactos, en orden, y el autor. Es el único test de las dos suites que detecta que el autor no se guarde (E9).
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí. Añadir, editar y eliminar tienen cada uno su aserción.

#### Caso AC1-002 · Sección en la navegación del panel

- **Salud:** 89. Bajo 100: `consultas_db` 80, `consultas_lectura` 80, `memoria_peak_mb` 46 y `memoria_final_mb` 83.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9` (#51). FAILED en los 8 anteriores desde `0036d3b`: «La navegación del panel no tiene el enlace Check-out».
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Las consultas suben de 10 a 11 en `7770bef` (#65, US-05) y el pico sube 95 KB. Las dos subidas están en la pestaña Bloques, por la que el test pasa antes de llegar a la sección, que sigue en 4 consultas y 107 KB (E1, C-2).
- **Observaciones de la prueba:** Un paso de navegación está en Ejecución. El tramo en FAILED no fue por falta del enlace: hasta `2aa7fc9`, la pestaña Bloques exigía `is_staff` y el administrador de la prueba no podía abrirla.
- **Qué hacer:**
  - A.2: mover la apertura de `/configuracion/` al Setup, con los textos de C-2. En la copia, el test hace 4 consultas antes y después de `7770bef`.
  - A.5: citarlo en ADR-G-13, en el que ya se apoya su Nota (C-6).
- **¿Se descarta con certeza?:** Sí: la causa está aislada por petición y la corrección se midió en los dos commits.

#### Caso AC1-003 · Crear el formulario cuando no hay uno

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`. Antes, ERROR o FAILED (C-1).
- **Veredicto:** Sano.
- **Por qué:** Abrir y guardar suman 11 consultas (9 lecturas y 2 escrituras), sin cambios. El pico sube 10,9 KB en `e61af05` (#49, identidad visual) y la mediana ya lo incluye.
- **Observaciones de la prueba:** La primera apertura ya crea el listado por defecto. Por eso «ninguno guardado» solo existe hasta ese momento, como explica su Nota.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC1-004 · Formulario incompleto

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`. Antes, ERROR o FAILED (C-1).
- **Veredicto:** Sano.
- **Por qué:** Los dos guardados rechazados hacen 8 lecturas y ninguna escritura, siempre. La memoria sube 13,7 KB en `e61af05` y baja 9,1 KB en `72ac1e6`, dentro de lo que cambian las plantillas.
- **Observaciones de la prueba:** No prueba un texto con solo espacios ni identificadores repetidos: los dos mutantes sobreviven (E9). El código los rechaza (E5).
- **Qué hacer:**
  - A.2: agregar los dos guardados de C-5.
- **¿Se descarta con certeza?:** Sí para lo que prueba; lo que falta se comprobó en E5.

#### Caso AC1-005 · Gestión sin el rol de administrador

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`. Antes, ERROR o FAILED (C-1).
- **Veredicto:** Sano.
- **Por qué:** Seis peticiones de tres clientes hacen 12 lecturas y 0 escrituras, con 0,193 MB de pico y sin saltos. Todas se rechazan antes de llegar al formulario.
- **Observaciones de la prueba:** Falta el validador, el único rol sin probar. Un cambio que le permite gestionar el formulario pasa inadvertido (E9), aunque hoy recibe `302` (E6).
- **Qué hacer:**
  - A.2: agregar el cuarto cliente, con los textos de C-5.
- **¿Se descarta con certeza?:** Sí para los tres clientes, y E6 cubre el cuarto.

#### Caso AC1-006 · Guardar sobre una versión que cambió

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`. Antes, ERROR o FAILED (C-1).
- **Veredicto:** Sano.
- **Por qué:** El guardado rechazado baja de 6 a 5 lecturas en `72ac1e6`, una mejora de la propia historia. El pico queda en 0,106 MB.
- **Observaciones de la prueba:** Detecta tanto que se ignore el choque como que la revisión no aumente (E9). Es secuencial. Su Nota cita ADR-G-12, que no menciona US-20.
- **Qué hacer:**
  - A.5: agregar el caso a ADR-G-12 (C-7).
- **¿Se descarta con certeza?:** Sí en secuencia. El choque simultáneo queda fuera por ADR-G-12.

#### Caso AC1-007 · Guardar sin token CSRF

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`. Antes, ERROR o FAILED (C-1).
- **Veredicto:** Sano.
- **Por qué:** El `403` llega con 0 consultas y 0,146 MB en todos los commits: Django corta la petición antes de la vista.
- **Observaciones de la prueba:** La etiqueta `sin_db` es correcta. El Setup activa la revisión del token, sin la cual el test no probaría nada.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

### AC2: Confirmación antes de guardar

#### Caso AC2-001 · Pop-up de confirmación

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores: «no entrega un pop-up».
- **Veredicto:** Sano.
- **Por qué:** Abrir la sección hace 5 consultas y usa 0,300 MB. La única escritura crea el listado por defecto, porque el Setup no deja uno guardado. La serie nace con la funcionalidad (C-3).
- **Observaciones de la prueba:** Comprueba el rol, que está oculto, la pregunta y los dos botones. Que el pop-up aparezca al guardar se verificó en E8.
- **Qué hacer:**
  - A.5: citarlo en ADR-G-13 (C-6).
- **¿Se descarta con certeza?:** Sí para el HTML que entrega el servidor.

#### Caso AC2-002 · Guardar sujeto a la confirmación

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores: el botón no existía (`None is not None`).
- **Veredicto:** Posible FP del resultado.
- **Por qué:** Pasa si `editor.js` contiene tres palabras, haga lo que haga con ellas. Con el script cambiado para publicar sin preguntar, para que cancelar publique o para que confirmar no haga nada, sigue en verde (E9).
- **Observaciones de la prueba:** Su Nota ya dice que comprueba «el vínculo […], no el clic». Hace la misma petición que AC2-001 (5 consultas) y añade la lectura del script.
- **Qué hacer:**
  - A.5: agregar US-20 AC2 y este caso a ADR-G-13, con los tres cambios que no detecta (C-6).
- **¿Se descarta con certeza?:** Hoy sí: E8 ejecutó el script y la confirmación funciona. La prueba, por sí sola, no permite afirmarlo ni avisará si se rompe.

### AC3: Versión vigente y campos obligatorios en el check-out

#### Caso AC3-001 · Check-out con la versión recién guardada

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`. Antes, ERROR o FAILED (C-1).
- **Veredicto:** Sano.
- **Por qué:** `72ac1e6` lo mejoró: de 19 a 18 lecturas, 120 KB menos de pico y de 55 a 50 ms. La memoria final sube 57 KB en ese commit y la mediana la absorbe.
- **Observaciones de la prueba:** Comprueba lo que debe verse y lo que no. No tiene el pico de C-4, porque no envía fotos.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-002 · Envío completo con el formulario modificado

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`. Antes, ERROR o FAILED (C-1).
- **Veredicto:** Defecto real (R-1).
- **Por qué:** El envío funciona, pero pasa de 19 a 23 consultas en `72ac1e6`: 3 `INSERT`, uno por ítem, y 1 lectura. La salud no lo muestra porque la mediana ya es 23 (C-3). E4 confirma que el costo crece con el listado.
- **Observaciones de la prueba:** Sigue la redirección a `/apoyo/`, así que 7 de las 23 consultas son de US-14. Han sido constantes y hacen falta para leer el aviso.
- **Qué hacer:**
  - A.1 (R-1): Etiqueta QA Baja y Observación QA breve que remita a la de US-15 AC2-001.
  - B: evidencia del pico de C-4, de 1877,5 KB en este test.
- **¿Se descarta con certeza?:** No se descarta: el costo por ítem se midió con cuatro tamaños de listado.

#### Caso AC3-003 · Envío sin un campo obligatorio

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`. Antes, ERROR o FAILED (C-1).
- **Veredicto:** Sano.
- **Por qué:** Dos envíos rechazados hacen 24 lecturas y 0 escrituras, sin cambios. Es el test más pesado de la historia (0,954 MB y 60 ms) porque dibuja el listado con errores dos veces.
- **Observaciones de la prueba:** Detecta que la hora de salida deje de ser obligatoria (E9). Las 6 consultas duplicadas vienen de repetir el envío, no de un defecto.
- **Qué hacer:**
  - B: evidencia del pico de C-4 (1879,0 KB).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-004 · «No» en el ítem añadido, sin evidencia

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`. Antes, ERROR o FAILED (C-1).
- **Veredicto:** Sano.
- **Por qué:** 12 lecturas constantes. El pico pasó de 0,59 a 0,67 MB con los campos que agregó `72ac1e6`, un costo que exige AC4.
- **Observaciones de la prueba:** Comprueba por separado el error de la observación y el de la foto, con sus textos.
- **Qué hacer:**
  - B: evidencia del pico de C-4 (1880,6 KB).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-005 · Envío con una versión anterior

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`. Antes, ERROR o FAILED (C-1).
- **Veredicto:** Defecto real (D-2).
- **Por qué:** El rechazo que prueba es correcto y cuesta 12 lecturas. El problema está en el paso siguiente: la página devuelta conserva la revisión 2 cuando la vigente es la 3, y tres reenvíos completos se rechazaron (E3).
- **Observaciones de la prueba:** Termina en el rechazo: no comprueba que el personal de apoyo pueda continuar. Al corregir D-2 conviene agregar esa aserción. Es el test que contradice la explicación de US-15 para el pico de C-4.
- **Qué hacer:**
  - A.1 (D-2): Etiqueta QA Baja y Observación QA con la Causa y la Corrección de D-2.
  - B: evidencia del pico de C-4 (1877,3 KB, con una petición previa en Setup).
- **¿Se descarta con certeza?:** No se descarta: se reprodujo tres veces, y abrir de nuevo el check-out lo resuelve.

#### Caso AC3-006 · Ítem con código HTML

- **Salud:** 100.
- **Resultado:** PASSED en los 29 commits desde `0036d3b`. Antes, ERROR o FAILED (C-1).
- **Veredicto:** Sano.
- **Por qué:** 12 lecturas constantes. El pico sube 57 KB en `72ac1e6`, que agregó al listado la foto y las recomendaciones finales.
- **Observaciones de la prueba:** Solo mira el texto del ítem en el listado. No mira el título de la sección ni el registro, donde tres mutantes sobreviven (E9). Hoy todo sale escapado (E7).
- **Qué hacer:**
  - A.2: ampliar el caso al título y al registro, con los textos de C-5.
- **¿Se descarta con certeza?:** Sí para el listado; E7 cubre el resto.

### AC4: Observaciones e imagen de integridad no modificables

#### Caso AC4-001 · Observaciones e imagen con un formulario reducido

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores: no existía `foto_final`.
- **Veredicto:** Sano.
- **Por qué:** 14 consultas (12 lecturas y 2 escrituras: el check-out y su única respuesta) y 0,586 MB, sin saltos en los 17 commits.
- **Observaciones de la prueba:** Hace el mismo envío que AC5-001 y solo cambia el oráculo. Es aceptable, porque cada uno responde a un criterio distinto.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-002 · Campos fijos en un formulario reducido

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores: no había campo de imagen.
- **Veredicto:** Sano.
- **Por qué:** Mostrar el listado hace 12 lecturas. El único cambio visible es de 4,5 KB en `0190b2b` (#55, auditoría de interfaz), bajo el piso de 8 KB.
- **Observaciones de la prueba:** Comprueba el vínculo entre cada rótulo y su campo. Usa el ítem `camara`, así que no ve que con el id `final` el rótulo de la foto cambia (D-1).
- **Qué hacer:** Nada propio: el caso nuevo AC4-004 cubre ese id.
- **¿Se descarta con certeza?:** Sí para los listados sin el id `final`.

#### Caso AC4-003 · Envío sin la imagen de la sala

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores: «Se aceptó un check-out sin la imagen».
- **Veredicto:** Defecto real (D-1).
- **Por qué:** Con el ítem `camara` el rechazo funciona (12 lecturas, 0 escrituras). Con un ítem de id `final`, el mismo envío sin foto responde `302` y deja el check-out con `foto_final` vacío (E2). El criterio dice que el administrador no puede quitar la imagen, y así la quita.
- **Observaciones de la prueba:** Detecta que la foto pase a ser opcional en el código (E9), pero no que un ítem la reemplace. Su Nota remite a un ADR que no existe (C-7).
- **Qué hacer:**
  - A.1 (D-1): Etiqueta QA Media y Observación QA con la Causa y la Corrección de D-1.
  - A.2: agregar el caso AC4-004, con los textos de C-5.
  - A.5: abrir el ADR sobre la imagen en una inasistencia y las observaciones obligatorias (C-7), y citarlo en la Nota.
- **¿Se descarta con certeza?:** No se descarta: se reprodujo, con su control, y desaparece con la corrección.

### AC5: Asistencia en todo check-out

#### Caso AC5-001 · Asistencia sin ítems de asistencia

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores: el check-out no tenía `asistio`.
- **Veredicto:** Sano.
- **Por qué:** 14 consultas y 0,585 MB, casi lo mismo que AC4-001, como corresponde a un envío idéntico. Ninguna métrica cambia en los 17 commits.
- **Observaciones de la prueba:** Afirma `asistio` verdadero con un listado que no pregunta por la asistencia, que es justo lo que pide AC5.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC5-002 · Ausencia sin ítems de asistencia

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores: «La inasistencia no se registró».
- **Veredicto:** Sano.
- **Por qué:** 13 consultas con 1 sola escritura, el check-out, porque una inasistencia no guarda respuestas. Usa 0,480 MB, menos que un envío con foto.
- **Observaciones de la prueba:** No afirma nada sobre la imagen ni las observaciones, que quedan vacías (E11). Que esa ausencia no cuente en Sanciones es D-1 de las conclusiones de US-15, no de esta historia.
- **Qué hacer:**
  - A.5: el ADR nuevo de C-7 decide si la inasistencia exige imagen y observaciones.
- **¿Se descarta con certeza?:** Sí para el registro de la ausencia. Lo demás depende del ADR.

#### Caso AC5-003 · Envío sin indicar la asistencia

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `72ac1e6`. FAILED en los 12 anteriores: «Se aceptó un check-out sin indicar la asistencia».
- **Veredicto:** Sano.
- **Por qué:** Se rechaza con 6 lecturas, la mitad que los demás envíos rechazados, porque la vista se detiene antes de cargar el listado.
- **Observaciones de la prueba:** No afirma el mensaje de error, pero sí que no se redirige ni se registra nada, que es lo que pide el caso.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

---

## 7. Salud global recalculada

Calculada con la reimplementación M1 sobre el mismo CSV:

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (sin correcciones) | 21 | 99 |
| Reproducción M1 | 21 | 99,47: igual en los 21 tests; el informe redondea |
| Previsión tras el consumo: sin etiquetas ni ajustes nuevos | 21 | **99,47** |
| Sin C-2 | 21 | **100** |
| Sin C-2, C-1, C-3 y C-4 | 21 | **100**: las otras tres no bajan ningún puntaje |

Tests que siguen bajo 100 en el último escenario:

| Test | Salud | Causa restante |
| --- | --- | --- |
| Ninguno | — | — |

El 100 no significa que no haya defectos: D-1, D-2 y R-1 están en tests con salud 100. En el ciclo siguiente, el caso nuevo AC4-004 tendrá salud 0 hasta que se corrija D-1; con los otros 21 en 100, la global sería 95,45. Esa baja sería real.

**Lo que esto dice de la herramienta.**

- B: evidencia para P-1 (un test de control vacío por commit). El pico de C-4 mide casi lo mismo, entre 1877 y 1881 KB, en cuatro tests distintos. AC3-005 muestra que una petición previa en Setup no lo evita, así que el test de control debería incluir también un envío con foto.
- B: `escalonPersistenteDe` señala `561bba1` como subida persistente en esos cuatro tests, aunque se revirtió dos commits después. Debería medir lo que persiste.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Destino | Prioridad |
| --- | --- | --- | --- | --- | --- |
| 1 | Impedir que un ítem con id `final` reemplace la foto obligatoria | Etiqueta y Observación QA de AC4-003; `src/uso/checkout/forms.py`, `identificador` | D-1 | A.1 | Media |
| 2 | Agregar el caso AC4-004 | `us-20-modificar-el-formulario-de-check-out.md` y su `.py` | D-1, C-5 | A.2 | Media |
| 3 | Mover la apertura de `/configuracion/` al Setup | El mismo `.md` y su `.py`, AC1-002 | C-2 (89 → 100) | A.2 | Media |
| 4 | Ampliar tres casos con los escenarios sin cubrir | El mismo `.md` y su `.py`: AC1-004, AC1-005 y AC3-006 | C-5 | A.2 | Media |
| 5 | Agregar US-20 AC1 y AC2 a ADR-G-13, con los cambios que AC2-002 no detecta | `docs/adr/adr-general.md`, ADR-G-13 | C-6 | A.5 | Media |
| 6 | Abrir un ADR: imagen y observaciones en una inasistencia; observaciones obligatorias | `docs/adr/adr-general.md`, siguiente número libre; Nota de AC4-003 | C-7 | A.5 | Media |
| 7 | Ofrecer junto al aviso un enlace a la versión vigente | Etiqueta y Observación QA de AC3-005; `reporte.html` | D-2 | A.1 | Baja |
| 8 | Guardar las respuestas con `bulk_create` | Etiqueta y Observación QA de AC3-002, que remite a US-15 AC2-001; `src/uso/checkout/services.py` | R-1 | A.1 | Baja |
| 9 | Agregar US-20 AC1 y AC1-006 a ADR-G-12 | `docs/adr/adr-general.md`, ADR-G-12 | C-7 | A.5 | Baja |
| 10 | Evidencia del pico de memoria para P-1 y para `escalonPersistenteDe` | `../qa-metricas/docs/pendientes-calculo-de-salud.md` | C-4 | B | Baja |

---

## 9. Referencias

- Ciclo QA: `docs/tests/qa-1-escribir-casos-de-prueba.md`, `docs/tests/qa-2-medir-y-generar-el-informe.md` (2.2, 5.4, 5.5), `docs/tests/qa-3-escribir-el-informe-de-conclusiones.md` (secciones 6 a 13), `docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`, `docs/tests/qa-5-trabajo-entre-ciclos.md` (5.1, 5.3).
- ADR: `docs/adr/adr-general.md` (ADR-G-12, ADR-G-13, ADR-G-15); `docs/adr/adr-us-15-checkout-de-constancia.md` (ADR-15-02). US-20 no tiene un archivo de ADR propio.
- Conclusiones hermanas en `de79529`: `informe_us-15_de79529_conclusiones.md` (C-3, D-1, R-1, E5) e `informe_us-14_de79529_conclusiones.md` (C-4, el reloj en UTC).
- Commits de `main` citados: `e940d8f` (inicio del repositorio), `f357707` (#3, reversión de US-02), `2865189` (#42, US-10), `0036d3b` («Primer borrador» del editor de check-out, sin número de PR en su título), `e61af05` (#49, identidad visual), `2aa7fc9` (#51, US-08 usuarios), `be6edc7` (#52, cierre de sesión del panel), `561bba1` (#53, US-12), `d7a12ff` (#54, US-02 publicar a solicitantes), `72ac1e6` (#50, US-20 formulario de check-out), `0190b2b` (#55, auditoría de interfaz), `50acfac` (#59, redacción del despliegue), `eed76db` (#64, servidor compartido), `7770bef` (#65, US-05 bloques por área), `d9c19fc` (#66, casos de prueba), `de79529` (#70, diagramas al día).
- Herramienta: `../qa-metricas/src/domain.js` (`analyze`, `scoreMetric`, `escalonPersistenteDe`), `../qa-metricas/config.json`, `../qa-metricas/docs/pendientes-calculo-de-salud.md` (P-1).
