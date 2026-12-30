# Decisiones de US-01: Inicio de sesión

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-01. El formato de las fichas, los estados, los tipos de decisión, el modo de cerrar un ADR y los números retirados están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-01-inicio-de-sesion.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-01 (cuenta desactivada), ADR-G-10 (puerta frente a roles), ADR-G-13 (navegador), ADR-G-14 (textos de AC7), ADR-G-16 (duración del bloqueo), ADR-G-17 (intentos de una cuenta desactivada), ADR-G-38 (defectos que CI omite) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-01-01 | El código de 6 dígitos frente al enlace de recuperación | Conflicto | Aceptado |
| ADR-01-02 | Reglas del código de 6 dígitos | Criterio abierto | Aceptado |
| ADR-01-03 | La ruta heredada `/login/` dentro de US-01 | Interpretación | Aplicado |
| ADR-01-04 | Ingreso sin JavaScript | Interpretación | Propuesto |
| ADR-01-05 | La puerta del solicitante con una sesión ya abierta | Criterio abierto | Propuesto |
| ADR-01-06 | El tiempo de respuesta como canal para descubrir cuentas | Alcance de las pruebas | Propuesto |

---

## ADR-01-01. El código de 6 dígitos frente al enlace de recuperación

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Conflicto |
| Propone | QA |
| Criterios | US-01 AC6, AC7 |
| Casos afectados | US-01 AC6-002 (el texto del botón, que hoy nombra el enlace), AC6-003, AC6-006, AC6-007, AC6-008, AC7-001 a AC7-008 |

**Contexto.** AC6 pide ofrecer el cambio de contraseña y hoy se hace con un enlace firmado por correo (Django). AC7 se agregó después: "El código tiene 6 dígitos, vence en 10 minutos y sirve una sola vez. Pedir uno nuevo anula el anterior." No dice si el código reemplaza al enlace, si convive con él o si es de otro flujo. Los casos de AC7 suponen que es el código de recuperación y quedan pendientes de implementación.

**Opciones.**

1. **El código reemplaza al enlace.** AC6-003, AC6-006, AC6-007 y AC6-008 se reescriben para usar el código; AC6-007 (vigencia y un solo uso del enlace) se funde con AC7-003 y AC7-004.
2. **Conviven.** Hay que escribir en AC6 o AC7 cuándo se usa cada uno. Se mantienen los casos de los dos y se agrega uno que pruebe que usar uno anula el otro.
3. **Es otro flujo** (por ejemplo, un segundo factor al iniciar sesión). Se reescriben AC7-001 a AC7-008 y AC6 queda como está.

**Propuesta.** Opción 1: un solo mecanismo de recuperación es más fácil de probar y de explicar. Un código corto es más cómodo en el celular que un enlace largo.

**Decisión.** Aceptada (2026-12-18): opción 1. El código reemplaza al enlace.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Falta para Aplicado.** US-01 AC6 y AC7 tienen la decisión desde `c8f2537`. Falta implementar el código de 6 dígitos: la recuperación usa todavía el enlace. US-01 AC6-003, AC6-006 a AC6-008 y AC7-001 a AC7-008 se saltan hasta entonces.

---

## ADR-01-02. Reglas del código de 6 dígitos

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-01 AC7 |
| Casos afectados | US-01 AC7-001, AC7-003, AC7-007, AC7-008 |

**Contexto.** El criterio llegó sin nombre (se le puso "Código de 6 dígitos de un solo uso") y deja abiertos detalles que los casos tuvieron que suponer.

**Opciones.** El criterio no da alternativas. Hay que confirmar o cambiar el supuesto de los casos en cada tema:

1. **Cómo llega el código:** por correo, al pedir el cambio de contraseña (AC7-001).
2. **Límite de los 10 minutos:** sirve a los 9 min 59 s y no a los 10 min 1 s; falta decir qué pasa justo a los 10:00 (AC7-003).
3. **Cuenta del código:** el código sirve solo para la cuenta que lo pidió (AC7-007).
4. **Intentos fallidos:** tras 5 códigos incorrectos seguidos el código queda anulado (umbral de AC5, `intentos_maximos`; AC7-008).
5. **Nombre del criterio:** "Código de 6 dígitos de un solo uso".

*Por qué importa el límite de intentos.* El criterio no lo pide, pero sin él un código de 6 dígitos con 10 minutos de vigencia se puede adivinar probando combinaciones. Es un riesgo de seguridad del mismo flujo (ciclo QA, qa-1, 6.3).

**Propuesta.** Confirmar los cinco supuestos; para el límite de los 10 minutos, que a los 10:00 exactos ya no sirva. Agregar al criterio el límite de intentos.

**Decisión.** Aceptada (2026-12-18): se confirman los cinco supuestos, con el límite de 5 intentos. A los 10:00 exactos el código ya no sirve.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Falta para Aplicado.** US-01 AC7 tiene los supuestos confirmados desde `c8f2537`, con el límite de 5 intentos. Falta implementar el código (ADR-01-01).

---

## ADR-01-03. La ruta heredada `/login/` dentro de US-01

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-01 AC1 ("La página debe mostrar un formulario con los campos…") |
| Casos afectados | US-01 AC1-003 |

**Contexto.** AC1-003 prueba que la ruta heredada `/login/` lleva a la puerta del solicitante sin perder la página que se pedía (`?next=`). Hasta `d9c19fc` la redirección descartaba la query string y el caso fallaba. `0ee34aa` (PR #67) la corrigió, que es lo que pide la opción 1, y AC1-003 pasa desde ese commit: falta registrar la decisión. AC1 pide mostrar el formulario y no habla de enlaces antiguos, así que no está claro si esa compatibilidad es parte de US-01. Viene de la auditoría de US-01 en `d9c19fc`.

**Opciones.**

1. **Es parte de US-01.** Se agrega a AC1 que los enlaces antiguos de ingreso llevan al formulario y conservan el destino. AC1-003 se mantiene; la redirección ya está corregida.
2. **No es parte de US-01.** AC1-003 se retira, o pasa a la historia que se haga cargo de las rutas heredadas, con la corrección ya hecha.

**Propuesta.** Opción 1: la ruta existe, hay enlaces y marcadores que apuntan a ella y la corrección ya está en `main`. Retirar el caso dejaría una ruta viva sin prueba.

**Decisión.** Aceptada (registrada el 2026-12-29), a pedido de QA: opción 1. La ruta heredada es parte de US-01.

**Historial.**

- **2026-12-20. Propuesto.**
- **2026-12-29. Aceptado.** La decisión es anterior: unas las tomó el equipo y otras las pidió el cliente, y no quedó anotado cuál fue el caso de esta ni su fecha. Se registra ahora porque el sistema ya funciona así.
- **2026-12-29. Falta para Aplicado.** Escribir en US-01 AC1 que los enlaces antiguos de ingreso llevan al formulario y conservan el destino.
- **2026-12-29. Aplicado.** US-01 AC1 lo dice. AC1-003 no cambia.

---

## ADR-01-04. Ingreso sin JavaScript

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-01 AC2 ("El campo de contraseña debe ocultar los caracteres ingresados…") |
| Casos afectados | US-01 AC2-004 |

**Contexto.** AC2-004 pide que la contraseña viaje por `POST` y no quede en la URL. Hasta `d9c19fc` el formulario de ingreso solo declaraba `hx-post`: si htmx no cargaba (sin JavaScript, por un error de red o por la política de contenido), el navegador lo enviaba por `GET` y la contraseña quedaba en la URL. Desde `0ee34aa` (PR #67) declara `method="post"` y AC2-004 pasa. Queda un punto abierto: sin htmx, el ingreso válido abre la sesión pero responde `204` sin `Location`, así que el navegador se queda en el formulario (auditoría de US-01 en `de79529`). AC2 habla de ocultar los caracteres; el envío por `POST` es una lectura del caso. Viene de la auditoría de US-01 en `d9c19fc`.

**Opciones.**

1. **El ingreso debe funcionar sin JavaScript.** Se agrega a AC2 que la contraseña se envía por `POST` también sin JavaScript. La vista responde además `302` al panel cuando la petición no trae `HX-Request`, y AC2-004 o un caso nuevo de AC3 lo prueba.
2. **El ingreso exige JavaScript.** Se deja el `204` como está. AC2-004 queda como protección de la contraseña (ciclo QA, qa-1, 6.3).

**Propuesta.** Opción 1: la mitad ya está hecha y protege la contraseña también cuando htmx falla por red o por la política de contenido; falta que quien ingresa así llegue a su panel.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-20. Propuesto.**

---

## ADR-01-05. La puerta del solicitante con una sesión ya abierta

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-01 AC3; caso de uso CU-01, curso 1b (versión 0.1, reemplazado por US-01 en ADR-G-22) |
| Casos afectados | US-01 AC3-006 |

**Contexto.** Cuando ya hay una sesión abierta del mismo rol, la puerta `/solicitante/entrar/` puede mostrar el formulario (`200`) o llevar al panel (`302`). Hoy muestra el formulario. El curso 1b del caso de uso solo dice que el sistema "no eleva sus privilegios y actúa de forma segura", y el oráculo de AC3-006 acepta las dos respuestas, así que en ese punto el test no puede fallar. ADR-G-10 resolvió la puerta frente a los roles, no la sesión del mismo rol. Viene de la auditoría de US-01 en `d9c19fc`.

**Opciones.**

1. **Lleva al panel (`302`).** Quien ya entró no vuelve a ver el formulario; para cambiar de cuenta hay que cerrar la sesión.
2. **Muestra el formulario (`200`).** Es lo que hace hoy. Permite entrar con otra cuenta sin cerrar la sesión, y la nueva reemplaza a la anterior.

**Propuesta.** Opción 1: es la respuesta habitual a una sesión ya abierta y deja un solo camino para cambiar de cuenta. Con cualquiera de las dos, AC3-006 fija el literal de esa respuesta.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-20. Propuesto.**

---

## ADR-01-06. El tiempo de respuesta como canal para descubrir cuentas

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Alcance de las pruebas |
| Propone | QA |
| Criterios | US-01 AC4 ("mensaje de error genérico"), AC5 |
| Casos afectados | Ninguno hoy; tocaría US-01 AC4-004 y AC5-010 |

**Contexto.** Una cuenta existente y una inexistente reciben el mismo mensaje, pero no cuestan lo mismo: la existente guarda el contador de fallos, así que hace más consultas. La diferencia de tiempo deja un canal para descubrir qué correos están registrados. AC4-004 y AC5-010 comparan las respuestas, no los tiempos, y pytest mediría el tiempo con poca precisión. Viene de la auditoría de US-01 en `d9c19fc`.

**Opciones.**

1. **No cubrirlo.** Se anota en las Notas de AC4-004 que el tiempo de respuesta queda fuera de las pruebas.
2. **Agregar un caso de tiempo** en AC4 con una tolerancia amplia. Puede dar resultados distintos según la carga de la máquina.
3. **Igualar el trabajo en el código** y probar el número de consultas de los dos caminos, que pytest mide con exactitud.

**Propuesta.** Opción 1, dejando el riesgo anotado: un caso de tiempo en pytest sería inestable, y la opción 3 cambia el código por un riesgo que ningún criterio pide cubrir.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-20. Propuesto.**
