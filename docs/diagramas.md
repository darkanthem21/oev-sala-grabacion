# Diagramas

## Cómo se dibujan y se compilan

Los diagramas son archivos PlantUML, con extensión `.puml`, en `docs/diagramas/<historia>/`.
Cada uno tiene al lado su imagen `.png` con el mismo nombre. La fuente se edita
a mano, salvo el modelo completo de la base, que lo escribe un script (ver [Modelo completo](#modelo-completo)).

En la carpeta de cada historia hay dos tipos de diagrama:

| Tipo | Nombre del archivo | Dónde se muestra |
|---|---|---|
| Secuencia | Lo que hace el escenario: `enviar-solicitud` | Este documento, en [Comportamiento](#comportamiento) |
| Casos de uso | `casos-de-uso`, o `casos-de-uso-a`, `-b` y `-c` si la historia se divide por actor (US-03a, US-03b) | [Casos de uso](tests/casos-de-uso.md#diagramas-de-casos-de-uso) |

Dos carpetas no son de una historia: `estructura/`, con la arquitectura y el modelo
de datos, y `qa/`, con el [protocolo QA](#protocolo-qa).

### El estilo común: `estilo.iuml`

Todos empiezan con `!include ../estilo.iuml`, así se ven iguales y nadie repite
el estilo en cada archivo. `docs/diagramas/estilo.iuml` define:

| Qué | Cómo |
|---|---|
| Resolución | `skinparam dpi 200`, para que el texto se lea al ampliar |
| Fuentes | **Noto Sans** para todo y **JetBrainsMono NF** para el código de las flechas y los encabezados de `alt`, `opt` y `loop` |
| Color por capa | Los estereotipos `<<presentación>>` (azul), `<<dominio>>` (morado) y `<<persistencia>>` (verde) colorean al participante. `hide stereotype` los oculta: se ve el color, no la palabra |
| Secuencia | `$secuencia()` numera los pasos, corta los textos largos y quita la fila de participantes del pie. Lo llaman todos los de secuencia |
| Comentarios | `$comentario("texto")` pone el texto en cursiva gris sobre una línea de código larga, separado con `\n` |
| SQL | `$sql("SELECT tabla")` le da fondo blanco a la operación, para que no la tachen las líneas de vida que cruza |
| Etapas | `$etapa("Nombre")` dibuja una franja que separa las partes del flujo |
| Otro diagrama | `ref over A, B : $diagrama("Título", "archivo")` remite a un recorrido que se dibuja aparte. Si está en la carpeta de otra historia, lleva la carpeta: `us-14/buscar-bloque` |
| Casos de uso | `$casos_de_uso()` agrega la dirección de izquierda a derecha, los colores de actores y casos, los estereotipos `<<externo>>` y `<<oculto>>` y el icono `<$varios>`. Solo lo llaman los diagramas de casos de uso |
| Lo demás | Sin sombras, mensajes alineados a la izquierda, retornos bajo la flecha y notas en amarillo claro |

Un diagrama de secuencia nuevo parte así:

```plantuml
@startuml nombre-del-archivo
!include ../estilo.iuml
$secuencia()
title Lo que hace el escenario (US-XX)

actor "Solicitante" as S
participant "<b>solicitudes.views</b>\n<size:11>solicitudes/views.py</size>" as N <<presentación>>
participant "<b>solicitudes.services</b>\n<size:11>solicitudes/services.py</size>" as V <<dominio>>
database "<b>PostgreSQL</b>\n<size:11>base oev</size>" as D <<persistencia>>

S -> N ++ : GET /ruta/ → vista(request)
N -> D ++ : $comentario("qué busca, en palabras")\n$sql("SELECT tabla")
return fila
N --> S : 200 · app/plantilla.html
deactivate N
@enduml
```

El nombre después de `@startuml` es el del archivo, sin extensión: PlantUML lo
usa para nombrar la imagen.

Uno de casos de uso llama a `$casos_de_uso()` después del `!include`:

```plantuml
@startuml casos-de-uso
!include ../estilo.iuml
$casos_de_uso()

actor "Solicitante" as S

rectangle "US-XX Título de la historia" {
  usecase "Lo que hace el actor\n<size:10><color:#616E7C>AC1</color></size>" as CU
}

S --> CU
@enduml
```

Qué va en ellos y cómo se leen está en
[Casos de uso](tests/casos-de-uso.md#diagramas-de-casos-de-uso).

### Los de `estructura/`

La arquitectura y el modelo de datos no usan `estilo.iuml`: son grafos de
Graphviz dentro de `@startdot`, con sus colores y fuentes en el propio archivo.
En `arquitectura.puml` cada elemento lleva su posición (`pos`, en puntos), para
que cada vista quede sobre su app: al agregar uno hay que ubicarlo a mano.

### Compilar las imágenes

Se necesita PlantUML y las dos fuentes de `estilo.iuml` instaladas. PlantUML las
busca por el nombre de familia exacto, `Noto Sans` y `JetBrainsMono NF`: si no
las encuentra usa otras, sin avisar, y la imagen sale distinta a las demás. En
macOS:

```sh
brew install plantuml
brew install --cask font-noto-sans font-jetbrains-mono-nerd-font
```

Las Nerd Fonts actuales instalan la familia como `JetBrainsMono Nerd Font`. Si
en el Catálogo Tipográfico no aparece `JetBrainsMono NF`, el código de las
flechas sale con otra fuente monoespaciada: hay que instalar una versión que
traiga ese nombre antes de compilar.

Desde la raíz del repositorio, la imagen queda al lado de su `.puml`. El comando
depende del tipo de diagrama:

| Diagrama | Cómo se compila |
|---|---|
| Secuencia | Con `PLANTUML_LIMIT_SIZE`. Sin esa variable PlantUML corta la imagen a 4096 px por lado, sin avisar, y muchos la pasan |
| Casos de uso | Con `-Playout=smetana`, el motor de disposición que trae PlantUML. No necesitan Graphviz: con él los elementos quedan en otras posiciones |
| `estructura/` y `qa/` | Con Graphviz |

```sh
# Un diagrama de secuencia
PLANTUML_LIMIT_SIZE=16384 plantuml -tpng docs/diagramas/us-10/solicitar-sancionado.puml

# Todos los de casos de uso
plantuml -Playout=smetana -tpng docs/diagramas/us-*/casos-de-uso*.puml

# La arquitectura, el modelo de datos y el protocolo QA
plantuml -tpng docs/diagramas/estructura/{arquitectura,modelo-datos}.puml docs/diagramas/qa/protocolo-qa.puml
```

Las imágenes de casos de uso están compiladas con PlantUML 1.2026.10 y sin
JetBrainsMono NF, así que sus `<<include>>` y `<<extend>>` salen en Noto Sans. Con
esa versión y sin esa fuente se obtiene la misma imagen, píxel a píxel.

`brew install plantuml` trae Graphviz consigo. Conviene una versión reciente: la 2.43, que
instalan varias distribuciones de Linux, da vuelta las puntas de algunas
relaciones del modelo de datos y la imagen queda con cardinalidades equivocadas.
Con la 16.1 sale bien.

`!include ../estilo.iuml` es relativo al `.puml`, así que funciona desde
cualquier carpeta. Se commitean juntos el `.puml` y su `.png`. Un `.puml`
cambiado con su `.png` viejo deja la documentación diciendo otra cosa que el
código.

## Comportamiento

Las secciones siguientes describen los escenarios con diagramas de secuencia de US-01 a US-18 y US-20. Los [casos de uso](tests/casos-de-uso.md#diagramas-de-casos-de-uso) también incluyen US-19.

### Cómo leerlos

| Elemento | Qué representa |
|---|---|
| Participante | Una parte del código con el nombre que tiene ahí (`personas.views`, `agenda`, la base) y, debajo, el archivo que la implementa. |
| Color | La capa: azul es presentación, morado es dominio y verde es persistencia. |
| Flecha | Una llamada, escrita como en su línea de código. Hacia la base, solo la operación SQL y la tabla. |
| Flecha a sí mismo | Una línea de código que esa parte ejecuta por dentro. |
| Comentario (cursiva gris) | Lo que hace la línea de código de abajo, en palabras. Va en las más largas. |
| Barra de activación | La llamada en curso. Toda llamada abre una, también las internas. |
| Retorno (punteado) | La variable donde queda el resultado. Lo que vuelve de la base es `fila` o `filas`. Lo que no devuelve nada, como `save()`, no tiene retorno. |
| Respuesta al actor | El código HTTP y la plantilla o la dirección, como `200 · uso/bloques.html`. |
| `alt`, `opt`, `loop` | Ramas, pasos opcionales y repeticiones, con la condición entre corchetes. Si un retorno decide la rama, cada rama lleva el suyo. |
| `break` | Una salida anticipada, como un `400` o un `404`. |
| Número | El orden del paso dentro del diagrama. |
| Franja con título | Una etapa del flujo. |
| `ref` | Un recorrido que se dibuja aparte, con su título y su archivo. |
| Nota | Por qué el código hace ese paso. |

Los argumentos se acortan cuando no cambian lo que pasa, y dentro de un
formulario `self.instance` es el modelo que se le pasó. El control de acceso por
rol (`solo_administradores`, `user_passes_test`) corre antes de cada vista y no
se dibuja.

### Inicio de sesión (US-01)

Las cuatro puertas, `/solicitante/entrar/`, `/configuracion/entrar/`,
`/validacion/entrar/` y `/apoyo/entrar/`, son la misma vista `entrar` con otros
argumentos: cada una dice qué rol deja pasar, a qué panel lleva (`destino`) y qué
título muestra. La página de cada una enlaza las otras tres con «Cambiar de puerta
de ingreso». La plantilla, la autenticación y el bloqueo son los mismos para
todas. `/soporte/entrar/` es la misma vista con `rol=None`, que deja pasar a
`is_staff` y lleva a `/admin/`. `/login/` solo redirige a la del solicitante, para
no romper enlaces viejos. Los diagramas siguen al solicitante, que es el rol de
US-01, y van separados por cómo termina el intento: con la clave correcta, con la
clave incorrecta o con la cuenta bloqueada.

![Clave correcta](diagramas/us-01/ingreso.png)

`_puede_pasar` se revisa después de autenticar y antes de `login()`. Sin el rol
de la puerta responde el mismo error que una clave mala, sin abrir sesión y sin
sumar un intento, porque la clave era correcta (AC4).

`django.contrib.auth` busca la cuenta y revisa la clave a través de
`personas`, porque `Usuario` es el modelo de usuario del proyecto. La busca sin
distinguir mayúsculas (`get_by_natural_key`), igual que la vista que cuenta los
intentos. La vista toma el correo de `form.cleaned_data` para que los espacios
al principio o al final tampoco alteren el conteo.

Si el ingreso lo pidió otra página, como el enlace de confirmación del correo de
aceptación (US-03), la puerta vuelve a ella (`next`) y no al panel del rol.
Solo si la dirección es de este sitio: `url_has_allowed_host_and_scheme`
descarta cualquier otra, así el formulario no sirve para mandar a alguien recién
autenticado a una página ajena.

Con la cuenta bloqueada la clave se revisa igual y la respuesta es el mismo
aviso que con una clave incorrecta. El contador queda igual.

![Clave incorrecta y bloqueo](diagramas/us-01/intento-fallido.png)

![Cuenta bloqueada](diagramas/us-01/cuenta-bloqueada.png)

Cuando la respuesta es 200, htmx reemplaza solo el formulario y conserva el
correo escrito.

La recuperación de clave (AC6) usa las vistas de Django y un enlace firmado
por correo. En [las rutas de recuperación](../src/oev/urls.py), la confirmación
pasa por [`ClaveNueva`](../src/personas/views.py). Al guardar la contraseña,
la misma operación reinicia el contador de intentos y levanta el bloqueo.

### Ir al panel desde la raíz (US-08)

Al entrar, cada puerta lleva a su `destino`. La raíz `/` es para quien ya tiene
sesión y vuelve al sitio. Como los roles son grupos de Django y una persona
puede tener varios (AC1), `destino_tras_login` los pregunta en orden de
prioridad, administración, validación y personal de apoyo, y manda al panel del
primero que tiene. Sin ninguno va al formulario de reserva, que es el panel del
solicitante (US-01 AC3). Si además es `is_staff`, es la cuenta técnica y va a
`/admin/` (ADR-08-03).

![Ir al panel desde la raíz](diagramas/us-08/ir-al-panel.png)

Cada `tiene_rol` es una consulta, y se deja de preguntar en el primer rol que la
persona tiene. Sin sesión, `login_required` manda a la puerta del solicitante con
`?next=/`. Cerrar sesión no tiene diagrama: es `LogoutView` de Django, que
vuelve a esa misma puerta.

### Elegir la unidad académica (US-02)

La solicitud siempre queda vinculada a una unidad, así que es lo primero que se
resuelve, después de revisar que la persona no tenga una sanción vigente
(US-10). Sin unidades activas no hay formulario; con una sola, el asistente la
fija solo y sigue al paso 1; con varias, pasa por `/solicitar/area/`. La unidad
queda en la sesión, como todo lo que se elige antes de enviar.

![Elegir la unidad académica](diagramas/us-02/elegir-area.png)

Cambiar de unidad desde el paso 1 (`?cambiar=1`) borra el día y los bloques ya
elegidos, porque se habían elegido para la otra.

### Elegir el día y los bloques (US-02)

Todos los pasos del asistente parten igual: `solicitar` revisa la sanción (US-10),
lee las unidades activas del usuario y `SolicitudWizard.ajustar_area` fija la
única que tenga, o lo manda a elegir si tiene varias y falta o dejó de estar
activa. Después `validar_acceso` decide el paso: si la sesión no completó los
anteriores, se atiende el primero que falta.

![Comprobar el acceso a un paso del asistente](diagramas/us-02/comprobar-acceso.png)

En el paso 1, el formulario comprueba que todos los bloques elegidos sigan
disponibles antes de guardar el horario en la sesión.

![Elegir el día y los bloques](diagramas/us-02/elegir-horario.png)

La fecha y los bloques los valida `SeleccionHorarioForm`, que es la misma regla
del calendario público: la fecha, con formato y dentro de los límites de reserva,
y los bloques, que sigan libres para ese usuario y que su unidad los pueda pedir
(US-05). Un bloque que el usuario ya tiene pendiente se rechaza aquí, igual que la
pantalla lo deshabilita. Si todo es válido queda en la sesión y se pasa al paso 2;
si no, vuelve el calendario con el error y lo que ya tenía elegido.

El calendario y el formulario calculan el mismo período de reserva. Empieza el
primer lunes que se puede pedir y termina el último día del mes que resulta de
sumar la anticipación máxima a ese lunes.

![Calcular los límites de reserva](diagramas/us-02/limites-reserva.png)

Al recuperar una fecha de la sesión o de la dirección, `fecha_de` devuelve
`None` si el formato es inválido o el día queda fuera del período.

![Validar la fecha elegida](diagramas/us-02/validar-fecha.png)

### Ver los bloques de un día (US-02)

Elegir un día no envía el paso 1. Cada día pedible del calendario es un enlace
con `hx-get` a `/solicitar/bloques/`, que devuelve solo la lista de bloques, y
htmx la pone en el panel. La fecha pasa por `FechaReservaForm.fecha_de`, la
misma regla del paso 1: una fecha escrita a mano fuera del período no muestra
bloques. La lista sale de `obtener_bloques_dia_para_usuario`, igual que en la
validación del paso 1: sin lo bloqueado (US-17), lo ya aceptado ni lo que es
solo para otras unidades (US-05), y con lo que el usuario ya pidió marcado y sin
poder elegirse.

![Ver los bloques de un día](diagramas/us-02/consultar-bloques.png)

Al consultar un día o cambiar de mes, el asistente comprueba que la unidad
de la sesión siga activa y pertenezca al usuario.

![Consultar la unidad del asistente](diagramas/us-02/unidad-del-asistente.png)

Para un día o un mes, `disponibilidad` reúne la plantilla semanal y los bloques
propios de cada fecha. Después descuenta los bloqueos vigentes.

![Descontar los bloqueos de la jornada](diagramas/us-02/jornada-disponible.png)

El formulario, la lista del día y el calendario usan el mismo servicio para
contar solicitantes y marcar los bloques que el usuario ya pidió.

![Buscar bloques para el usuario](diagramas/us-02/bloques-del-dia.png)

### Cambiar de mes en el calendario (US-02)

Las flechas y el selector de mes y año piden `/solicitar/calendario/` con htmx.
Esa vista responde la página del calendario (`calendario.html`) y htmx toma de
ella solo el componente (`hx-select="#calendario-componente"`).
`construir_calendario_contexto` lleva el mes pedido a los límites de reserva y
marca qué días tienen algún bloque libre (`obtener_dias_con_disponibilidad`).

![Cambiar de mes en el calendario](diagramas/us-02/cambiar-mes.png)

La petición incluye la fecha ya elegida (`hx-include`), para que el día siga
marcado en el mes nuevo. Con esa fecha la vista también calcula sus bloques, que
van en la respuesta pero quedan fuera de lo que htmx toma: la lista del paso 1 no
cambia. El `POST` de esa vista, con su propio botón de confirmar, no tiene
diagrama: no es parte del asistente y solo se alcanza sin JavaScript, desde el
selector rápido.

Al abrir el paso 1 o navegar entre meses, el calendario ajusta el mes al
período permitido y recupera los bloques de la fecha elegida si sigue vigente.

![Preparar el calendario del paso 1](diagramas/us-02/preparar-calendario.png)

Para habilitar un día basta un bloque que la unidad pueda pedir, sin reserva
aceptada ni solicitud pendiente del propio usuario.

![Buscar días disponibles del mes](diagramas/us-02/dias-disponibles.png)

### Completar los datos de la actividad (US-02)

`SolicitudForm` se usa sin el campo de términos (`exigir_terminos=False`),
porque se aceptan en el paso 3. La cantidad de personas y las filas de
acompañante están en formularios distintos, así que la regla que las cruza
(AC6) vive en `services.revisar_acompanantes`. En el paso 2, el asistente guarda
lo escrito como borrador antes de ajustar la unidad y revisar el horario.
Así se puede cambiar de horario sin volver a llenar el paso.
Un borrador no pasa al paso 3.

Desde el paso 2, `motivo_horario_invalido` revisa en cada envío que el horario
guardado en la sesión se pueda pedir todavía. Si alguien lo tomó, lo bloquearon o
le cambiaron la hora, se borra solo el horario y se vuelve al paso 1 con el
motivo y «Elige otro horario.»

![Completar los datos de la actividad](diagramas/us-02/datos-actividad.png)

Los pasos 2 y 3 y el guardado comprueban la fecha máxima, los bloques y las
solicitudes que podrían impedir la reserva. Al crear la solicitud, el modelo
también comprueba la fecha mínima.

![Comprobar que el horario todavía se pueda pedir](diagramas/us-02/horario-invalido.png)

### Enviar una solicitud de reserva (US-02)

El envío es el paso 3 del asistente y exige aceptar los términos y condiciones
(AC10); si la Oficina todavía no los publica, no se puede enviar. El guardado es
una transacción atómica dentro de `guardar_solicitud_completa`: la `Solicitud`
con la fecha elegida y la validación pendiente (AC5), un `SolicitudBloque` por
bloque y los acompañantes declarados (AC6). Parte bloqueando la fila de la
cuenta, así una sanción o un segundo envío a la vez esperan su turno.

Un horario que dejó de valer se detecta antes de guardar y devuelve al paso 1,
como en el paso 2. Si se pierde justo entre esa revisión y el guardado, la
transacción se deshace entera y la vista vuelve a mostrar el paso 3 con el error.

Superar el tope mensual o el máximo de bloques por solicitud no impide enviar: el
paso 3 lo avisa y la solicitud queda marcada (`sobre_tope_mensual`,
`sobre_bloques_por_solicitud`) para que el validador lo vea (US-07).

![Enviar una solicitud de reserva](diagramas/us-02/enviar-solicitud.png)

Con los términos aceptados, el servicio bloquea la cuenta, revisa de nuevo la
sanción y el horario, calcula los topes y guarda la solicitud.

![Guardar la solicitud completa](diagramas/us-02/guardar-solicitud.png)

Dentro de la misma transacción, el servicio valida y guarda cada bloque y
registra a los acompañantes. Si falla una validación, se deshace todo el envío.

![Guardar los bloques y acompañantes](diagramas/us-02/guardar-bloques.png)

`SolicitudBloque.save()` vuelve a llamar a `clean()` después de `full_clean()`,
así que las consultas de validación de cada bloque se hacen dos veces.

Al guardar, la vista limpia la sesión del asistente y redirige a
`/solicitar/enviada/<id>/`. La confirmación consulta el estado actual de la
solicitud y solo la muestra a quien la envió.

![Ver la solicitud recién enviada](diagramas/us-02/solicitud-enviada.png)

### Abrir el panel del validador (US-07)

El panel es la Jornada semanal de Configuración con quién pide cada bloque
adentro. `validacion.cargar()` lee, con un número fijo de consultas, lo que esa
agenda dibuja: las pendientes desde hoy que tienen bloques, las ya aceptadas de
esas semanas, lo resuelto hoy por cualquier validador (AC5), los bloques que se
pueden pedir en cada fecha, los días bloqueados enteros con su razón (US-17), las
unidades con su prioridad y su nota, y el corte de cada fecha con pendientes
(US-06). Cada solicitud trae además sus marcas: si al enviarla superaba el tope
mensual o el máximo de bloques. Devuelve la forma que espera la
plantilla, que no sabe de modelos. La pestaña Validación del administrador es la
misma vista con otro envoltorio: `panel_validacion_admin` incluye
`_validacion.html` dentro de `panel.html`.

![Abrir el panel del validador](diagramas/us-07/ver-panel.png)

Al abrir cualquiera de los dos paneles, `validacion.cargar()` calcula el rango
de semanas y reúne los datos que necesita la agenda.

![Cargar los datos de la agenda](diagramas/us-07/cargar-agenda.png)

El resto ocurre en el navegador. `panelValidador`, el componente de Alpine de
`_validacion.html`, arma cada día de la semana con sus bloques y, en cada uno,
las solicitudes que lo piden, ordenadas por prioridad de la unidad (AC2). Un bloque
quitado o bloqueado en una fecha no se dibuja, porque nadie lo puede tener: al
quitarlo se rechazaron o cancelaron sus solicitudes. Un día bloqueado entero lo
dice en la cabecera de su columna.

### Resolver una solicitud con tope (US-07)

Se aprueba o se rechaza la solicitud entera. Aprobar una que choca con otras
las rechaza enteras con el mismo motivo, por eso el motivo es obligatorio: es
lo que les llega a quienes pierden (AC4). `resolver()` bloquea la solicitud y
sus rivales en orden de id, así dos validadores que deciden el mismo bloque a
la vez quedan en fila y el segundo ve lo que hizo el primero (AC3). Cada
resolución queda con `resuelta_por`, `resuelta_en` y `motivo_resolucion` (AC5),
y el correo sale solo cuando la transacción se confirma.

El motivo necesita al menos 10 caracteres: un contador dice cuántos faltan y el
botón se enciende al llegar. Con las filas ya bloqueadas, `resolver()` rechaza
aprobar una solicitud para hoy o para una fecha pasada, porque no alcanzaría a
confirmarse (US-03), y una con un bloque quitado, bloqueado o ya aprobado a otra
persona.

![Resolver una solicitud con tope](diagramas/us-07/resolver-tope.png)

Con o sin tope, el servicio comprueba que la solicitud siga pendiente. Al
aprobar, también revisa la fecha y la disponibilidad de cada bloque.

![Guardar la resolución y avisar](diagramas/us-07/guardar-resolucion.png)

La pantalla cambia solo si el servidor respondió `{"ok": true}`. Si la sesión
venció, la respuesta es la página de ingreso y no JSON, y el panel avisa que no
se pudo guardar. Mientras va el pedido los botones se apagan (`enviando`): un
doble clic mandaría dos, y el segundo respondería que ya fue resuelta aunque se
guardó.

El correo de una aprobada trae el enlace para confirmar la asistencia (US-03).
La vista le pasa a `resolver()` el esquema y el dominio del sitio (`url_base`)
para armar el enlace completo; sin ellos, el correo sale sin enlace.

### Resolver una solicitud sin tope (US-07)

Sin rivales, aprobar no pide motivo. Rechazar sí, y se confirma en la misma
ficha, donde sale también el aviso si falta. Si otro validador ya la resolvió o
el solicitante la retiró, el servidor lo dice y el panel lo muestra. Antes de
enviar, la pantalla solo revisa el largo del motivo, para avisar rápido: el
servidor lo vuelve a revisar, junto con todo lo demás.

![Resolver una solicitud sin tope](diagramas/us-07/resolver-sin-tope.png)

### Comparar las prioridades de un horario en disputa (US-06)

Cada unidad tiene una prioridad de 1 a 99, donde 1 es la más alta y se puede
repetir. Cuando dos o más solicitudes piden el mismo bloque, el panel las ordena
por esa prioridad y, si empatan, por orden de envío, y muestra al lado la nota de
cada unidad. Todo ocurre en el navegador, con los datos que ya trajo
`validacion.cargar()`.

![Comparar las prioridades](diagramas/us-06/comparar-prioridades.png)

La prioridad ordena y avisa, pero no decide: se puede aprobar cualquiera de las
solicitudes. Si el plazo para pedir esa fecha sigue abierto, el panel lo dice
antes de aprobar, y avisa si todavía puede llegar una solicitud de una unidad con
más prioridad (AC4 y AC5).

### Ver que un horario está en disputa (US-06)

En Próximas de Mis solicitudes, `con_disputa()` marca las solicitudes pendientes
que comparten un bloque del mismo día con otra pendiente. La fila lo dice, junto
con el plazo para pedir ese horario, sin decir quién más lo pide (AC9).

![Ver que un horario está en disputa](diagramas/us-06/plazo-en-disputa.png)

El plazo es `corte_de`, la misma regla con que el calendario deja pedir una
fecha, calculada al revés: desde la fecha hacia el día y la hora límite. Por eso
cambia con las Reglas (US-04) y no se guarda en la solicitud.

### Consultar el historial de resoluciones (US-11)

«Resueltas hoy» (US-07 AC5) muestra solo el día; el historial muestra todo lo
que se aprobó o rechazó, de cualquier validador o del administrador.
`Solicitud.objects.resueltas()` es lo que tiene `resuelta_en`, y ese campo lo
escriben `resolver()` y `liberar()`, que rechaza a nombre del administrador la
pendiente que pierde su horario. Las pendientes y las retiradas quedan fuera
sin preguntar por su estado. Los filtros llegan por GET en
`HistorialValidacionForm`: la dirección se puede compartir y los enlaces de
página los repiten. La fecha se compara en America/Santiago
(`resuelta_en__date`), así una resolución de las 22:30 cuenta para ese día y no
para el siguiente, como diría UTC. La página se arma con un número fijo de
consultas, tenga las filas que tenga.

![Consultar el historial](diagramas/us-11/ver-historial.png)

Es la misma vista para el validador y el administrador: `_envoltorio_validacion`
elige `panel.html`, con la pestaña Validación, o `_base_validador.html`, que
tienen los mismos bloques. Como Mis solicitudes (US-09), htmx pide solo la tabla
y el botón Atrás del navegador pide la página entera. La respuesta declara
`Vary: HX-Request, HX-History-Restore-Request`, porque la restauración de htmx
usa ambas cabeceras para distinguir la página completa de la tabla.

Lo resuelto es de solo lectura también en `/admin/`: `SolicitudAdmin` niega
cambiar y borrar una solicitud con `resuelta_en`, y lo mismo sus bloques y
acompañantes, en línea y en sus propias páginas. El borrado en lote pregunta
fila por fila, así que una resuelta tampoco cae entre otras.

### Guardar los parámetros del sistema (US-04)

La bitácora de quién cambió qué es el AC4, y es lo que obliga a que el guardado
sea una transacción: unos parámetros cambiados sin su fila de bitácora son justo
lo que el criterio pide evitar.

![Guardar los parámetros](diagramas/us-04/parametros.png)

El rango se escribe una sola vez, en los validadores del modelo, y lo revisa el
servidor. La vuelta por redirección es para que recargar no reenvíe el
formulario y duplique filas en la bitácora. `changed_data` deja fuera lo que no
cambió, así que guardar sin tocar nada no ensucia el historial. Los términos y
condiciones no pueden quedar vacíos, porque sin ellos nadie podría enviar una
solicitud (US-02 AC10).

### Ver los parámetros y los últimos cambios (US-04)

Es la vuelta de Guardar: la pestaña Reglas con los valores vigentes y los últimos
15 cambios de la bitácora, con quién los hizo (AC4). El historial completo está
en la administración de Django; aquí basta con lo último, que es como se nota un
cambio ajeno. `Parametros.cargar()` es el único punto de entrada a la fila y la
crea con los valores del cliente si todavía no existe (AC2).

![Ver los parámetros y los últimos cambios](diagramas/us-04/ver-reglas.png)

Cuántos cambios quedaron, o que no había nada que cambiar, llega como mensaje
de Django en la sesión, y `base.html` lo dibuja como aviso flotante.

### Crear o editar una unidad (US-05)

Nueva unidad y Editar son dos diálogos de la pestaña Unidades que envían al mismo
`POST`, con `accion=crear` o `accion=editar`. `AreaForm.clean_nombre` busca otra
con el mismo nombre sin distinguir mayúsculas, porque el índice único sí las
distingue. La prioridad es un entero de 1 a 99, y 1 es la más alta (US-06).
Guardar y registrar van en una transacción, como en Reglas, para que ninguna
unidad cambie sin dejar su registro.

![Crear o editar una unidad](diagramas/us-05/guardar-area.png)

La administración de Django usa el mismo registro: `AreaAdmin.save_model` llama
a `cambios_de_area` y `registrar_cambios`, y no deja borrar unidades.

### Desactivar o reactivar una unidad (US-05)

Las unidades no se borran (AC3). Desactivar es un `UPDATE` condicionado al estado
contrario, así un doble clic deja un solo registro. Al pedir, el solicitante
solo ve sus unidades activas; las solicitudes que ya la usan no cambian.

![Desactivar o reactivar una unidad](diagramas/us-05/desactivar-area.png)

### Crear una cuenta (US-08)

Nueva cuenta y Editar comparten la vista y el formulario. `UsuarioForm` revisa
que el correo no se repita sin distinguir mayúsculas y que haya al menos un rol.
`guardar_usuario` aplica las reglas que no son de un campo (el rol Administrador
lo da solo el superusuario, un solicitante necesita una unidad activa) y guarda la
cuenta, sus roles y su registro en una transacción. Si la cuenta no tiene el
rol Solicitante, se quitan sus unidades. La contraseña inicial se genera al
azar y la persona crea la suya con un enlace de recuperación (US-01 AC6).

![Crear una cuenta](diagramas/us-08/crear-cuenta.png)

El correo sale después de la transacción: si falla, la cuenta queda creada y el
administrador lo reenvía desde la ficha. `UsuarioAdmin` usa el mismo registro
desde `/admin/` y no deja borrar cuentas.

### Desactivar una cuenta (US-08)

Antes de desactivar, la ficha cuenta lo que la persona tiene abierto de hoy en
adelante (AC4). `personas` no importa `solicitudes`: lo pregunta por la relación
inversa, `cuenta.solicitudes`. La regla del último administrador (AC6) vive en
`Usuario.save` y en una señal de `groups`, así que rige igual desde la pestaña,
`/admin/` o el shell.

![Desactivar una cuenta](diagramas/us-08/desactivar-cuenta.png)

### Cargar cuentas desde una planilla (US-08)

La vista previa y la confirmación son dos `POST`. Entre uno y otro, lo leído
espera en la sesión; al confirmar se revisa de nuevo contra la base, por si
alguien cambió una cuenta entremedio. A una cuenta que ya existe solo se le
suman roles y unidades (AC9).

![Cargar cuentas desde una planilla](diagramas/us-08/cargar-planilla.png)

### Editar la plantilla semanal de bloques (US-04)

En la vista semanal, «Siguientes semanas» cambia la plantilla. Con «Solo esta
semana», agregar crea un bloque con fecha. Quitar uno de la plantilla lo deja
fuera de jornada con un bloqueo para esa fecha.

El botón Guardar agrega un bloque si el formulario viene sin identificador y
edita el bloque indicado en caso contrario. Al agregar, la vista rechaza con
400 los días fuera de lunes a viernes. «Solo para» limita el bloque a las
unidades marcadas. Si se deja vacío, cualquiera puede pedirlo.

![Agregar o cambiar un bloque](diagramas/us-04/bloque-guardar.png)

Al cambiar la hora, el sistema crea un bloque con `vigente_desde` igual a hoy.
Si reemplaza al original, lo desactiva y fija su `vigente_hasta` en hoy. Así las
reservas anteriores conservan su hora. Una excepción semanal hereda las unidades
de la plantilla. Si solo cambian las unidades de la plantilla, se actualizan en
el mismo bloque.

![Cambiar la hora o las unidades](diagramas/us-04/bloque-cambiar.png)

Antes de quitar un bloque, el administrador confirma las solicitudes y reservas
afectadas, si las hay. Reponer el bloque después no recupera las solicitudes
rechazadas ni las reservas canceladas.

![Quitar y reponer un bloque](diagramas/us-04/bloque-quitar.png)

Para reponer una fecha omitida se levanta el bloqueo de esa semana. Al reponer
un bloque desactivado se crea una copia vigente desde hoy con las mismas
unidades, siempre que el horario siga libre.

![Reponer un bloque](diagramas/us-04/bloque-reponer.png)

Con htmx, el editor reemplaza la rejilla completa. Sin htmx, la lista por
confirmar requiere la página completa y las demás respuestas redirigen a
la semana elegida, con los errores como avisos flotantes.

![Responder al editor semanal](diagramas/us-04/responder-semana.png)

Cambiar la hora y quitar un bloque avisan a `solicitudes` igual que un bloqueo,
con las señales `pedidos_vivos` y `horario_quitado` (ver
[Bloquear la sala en unas fechas](#bloquear-la-sala-en-unas-fechas-us-17)).

### Ver la jornada en la vista mensual (US-04)

Es la vista con que abre el panel del administrador: la mensual es la de por
defecto, a pedido del cliente. Sirve para revisar, no para editar. La columna
de cada día resume cuántos bloques y horas tiene la plantilla ese día y si se
sale del molde. Las celdas muestran los bloqueos por fecha (US-17). Al pie va el
registro de los últimos bloqueos y levantamientos (US-17 AC6).

![Ver la jornada en la vista mensual](diagramas/us-04/ver-mes.png)

El panel de cada bloqueo dice quién lo puso, y `bloqueos_por_fecha` trae el
bloque pero no a esa persona: la plantilla hace una consulta por cada bloqueo
del mes. La pestaña Unidades se describe en
[Crear o editar una unidad (US-05)](#crear-o-editar-una-unidad-us-05).

### Ver mis solicitudes (US-09)

El historial lista todas las solicitudes del usuario, de cualquiera de sus
unidades, con la unidad, la fecha, los bloques y el estado. Se separa en Próximas y
Anteriores por día calendario: una solicitud es próxima si su fecha es hoy o
posterior, aunque la hora de sus bloques ya haya pasado. Esas reglas
viven en `SolicitudQuerySet` (`de`, `proximas`, `anteriores`, `con_detalle`) y
no en la vista, porque son del dominio: la vista solo elige la pestaña, pagina y
responde. La fecha es un campo de la solicitud, así que filtrar y ordenar no
toca los bloques.

![Ver mis solicitudes](diagramas/us-09/ver-mis-solicitudes.png)

Al consultar el historial o retirar una solicitud con htmx, `_contexto_historial`
prepara la pestaña, la página y los totales.

![Preparar la página de solicitudes](diagramas/us-09/preparar-historial.png)

Cada página muestra hasta 20 solicitudes. El paginador y las dos pestañas
hacen tres consultas de conteo. La tabla obtiene las solicitudes con su unidad
y luego sus bloques. En Próximas, la primera consulta de filas también marca
las disputas y la vista calcula el plazo para cada solicitud (US-06).

La página completa y las respuestas parciales usan la misma tabla. En
Anteriores, la plantilla consulta las filas al recorrer la página. En Próximas,
la vista ya las cargó para calcular los plazos.

![Dibujar la tabla de solicitudes](diagramas/us-09/dibujar-tabla.png)

Cambiar de pestaña o de página es el mismo `GET` con htmx, que
recibe solo `_tabla_historial.html` y actualiza la dirección. Si htmx restaura
el historial sin tenerlo en caché, pide la página entera, y `Vary: HX-Request`
evita que el navegador confunda una respuesta con la otra.

### Retirar una solicitud propia (US-09)

Solo se retira una solicitud que la Oficina todavía no revisa. Pasa a
`RETIRADA`, un estado más de la validación, y no se borra: sigue en el historial.
`CANCELADA` queda para el flujo de confirmación. La disponibilidad y la regla de
bloque ya pedido cuentan solo las pendientes y aceptadas, así que el bloque
retirado queda libre sin tocarlas.

![Retirar una solicitud propia](diagramas/us-09/retirar-solicitud.png)

La confirmación es un `<dialog>` propio: el script intercepta `htmx:confirm` y
la petición sale solo si se confirma. El retiro es un único `UPDATE`
condicionado a que la solicitud siga pendiente y sea del usuario, para no pisar
al validador si decide en el mismo instante. Si no aplica, el mensaje es el
mismo sea ajena, inexistente o ya revisada. Con htmx vuelve la tabla en la misma
pestaña y página, y el mensaje llega fuera de banda como aviso flotante. Sin
htmx, la vuelta es por redirección al historial.

### Confirmar la asistencia (US-03)

El correo de una solicitud aceptada trae un enlace a
`/solicitar/mis-solicitudes/<id>/confirmar/`, el mismo de **Confirmar
asistencia** en Mis solicitudes. Abrirlo solo muestra la reserva; confirma el
botón, con un `POST`, para que un lector de correo que abre los enlaces no
confirme por su cuenta. Sin sesión, la puerta del solicitante vuelve al enlace
después de entrar (`next`, ver Clave correcta).

![Confirmar la asistencia](diagramas/us-03/confirmar-asistencia.png)

Tanto al confirmar como al cancelar, la vista busca la reserva al abrir el
enlace y de nuevo al enviar el formulario. Si es ajena o no existe, responde 404.

![Buscar una reserva propia](diagramas/us-03/buscar-reserva.png)

Se confirma hasta el día anterior, y solo una aceptada que no esté confirmada ni
cancelada. La regla está dos veces: `Solicitud.puede_confirmarse` decide si la
página muestra el botón, y el `UPDATE` condicionado de `confirmar_solicitud` es
el que vale, como al retirar. Si entre abrir la página y el clic la reserva
cambió o llegó el día, no se confirma y vuelve a Mis solicitudes con el aviso.

### Recordar la confirmación (US-03)

El servidor no tiene cron, así que el stack suma el servicio `tareas`: la misma
imagen que `web`, con un bucle que corre `recordar_confirmaciones` cada hora. El
comando avisa a cada reserva aceptada que entró al plazo de confirmación
(`plazo_confirmacion_dias`) sin confirmar, cancelar ni recordatorio previo. La
marca es el paso a `PENDIENTE` con `recordatorio_enviado_en`, y va después del
correo: si el envío falla, la vuelta siguiente lo reintenta, y correrlo dos
veces no repite avisos. La franja que avisa en la página no depende del correo,
porque `por_confirmar` mira la fecha y el mismo plazo.

![Recordar la confirmación](diagramas/us-03/recordatorio.png)

Una aceptada que llega a su día sin confirmar no cambia de fila: `estado_clave`
la calcula como **no confirmada** por la fecha, y el personal de apoyo la ve sin
check-out pendiente.

### Cancelar la reserva (US-03)

`/solicitar/mis-solicitudes/<id>/cancelar/` es el enlace del recordatorio y de
**Cancelar reserva** en Mis solicitudes. Como al confirmar, el `GET` solo
muestra la reserva y es la segunda confirmación; cancela el `POST`. Se puede
cancelar una aceptada, confirmada o no, hasta que empiece su primer bloque.

![Cancelar la reserva](diagramas/us-03/cancelar-reserva.png)

Al recibir el formulario, el servicio vuelve a comprobar la hora de inicio.
Si la reserva tiene un validador registrado, le avisa tras guardar el cambio.

![Guardar la cancelación y avisar](diagramas/us-03/guardar-cancelacion.png)

La regla del primer bloque no cabe en un `UPDATE` condicionado, así que
`cancelar_solicitud` bloquea la fila (`select_for_update`) y la revisa: si en
otra pestaña confirma al mismo tiempo, una espera a la otra. Desde el lunes de
la semana de la reserva, cancelar cuenta como inasistencia
(`cancelar_cuenta_inasistencia`, calculado con `cancelada_en`). El correo a
quien la aprobó sale solo si la cancelación quedó guardada.

### Ver los bloques del día (US-14)

Cada ticket es un bloque de una solicitud aceptada en una fecha
(`SolicitudBloque`), y `services._tickets()` es el único punto que lo consulta.
Las pendientes no se listan (AC4): todavía pueden rechazarse. Todos los del
personal de apoyo ven todos los bloques (AC7), porque el modelo no tiene a quién
asignarlos.

![Ver los bloques del día](diagramas/us-14/bloques-del-dia.png)

Las canceladas se listan marcadas en vez de desaparecer (AC5), para que nadie se
quede esperando a alguien que ya avisó. Una fecha mal escrita en la dirección no
es un error: se muestra hoy.

### Check-out de un bloque terminado (US-14)

El botón solo aparece cuando el bloque terminó y su reserva no quedó cancelada ni
sin confirmar, y la vista repite esa revisión. Si el check-out ya está hecho, la
misma dirección muestra el reporte.

![Entrar al check-out](diagramas/us-14/checkout-entrar.png)

Al abrir, registrar o corregir un check-out, la búsqueda exige el código completo
del bloque. El reporte de incidencias usa la misma búsqueda.

![Buscar un bloque por código](diagramas/us-14/buscar-bloque.png)

Lo primero que se registra es si el solicitante asistió. Si no asistió, el
check-out queda guardado ahí mismo, sin preguntas ni fotos. Si asistió, todavía
no se guarda nada: la página pasa al checklist de cierre (US-15).

![Registrar la asistencia en el check-out](diagramas/us-14/checkout-registrar.png)

Al guardar, la vuelta es por redirección, a la lista del día del bloque.

### Completar el checklist de cierre de la sala (US-15)

El checklist son las preguntas que publicó el administrador (US-20), agrupadas en
secciones y con respuesta Sí o No. Cada No exige una observación de al menos 10
caracteres y una foto de integridad. Al final se piden siempre la hora efectiva
de salida, las observaciones finales y la fotografía final de la sala.

![Completar el checklist de cierre de la sala](diagramas/us-15/completar-checklist.png)

El navegador conserva las respuestas en la pestaña e intenta reducir las fotos
de más de 5 MB. Cuando el formulario es válido, el servidor guarda el cierre y sus evidencias.

![Guardar el checklist y las fotos](diagramas/us-15/guardar-checklist.png)

Todo se valida en el servidor y se guarda en una transacción, con el ticket y el
listado bloqueados: dos envíos del mismo bloque no crean dos reportes, y si el
listado cambió mientras se respondía se pide volver a revisarlo. El reporte guarda
una copia de las preguntas, para que publicar otro listado no cambie lo que se
respondió. Los detalles comunes con la edición están en [Editar el listado y
registrar un check-out](#editar-el-listado-y-registrar-un-check-out-us-20).

### Reporte de incidencias para el personal de apoyo (US-16)

Una incidencia es cada pregunta del check-out respondida No. No se registra
aparte: sale de `RespuestaCheckout.objects.faltas_integridad()`. La pestaña
Incidencias del panel de apoyo lista los check-outs que tienen alguna, de
cualquier autor, y el reporte de cada uno muestra las preguntas incumplidas con
su observación y su foto. Se puede ver una sola con «Seleccionar incidencia».

![Reporte de incidencias de un check-out](diagramas/us-16/ver-incidencias.png)

El personal de apoyo y el administrador usan la misma vista para descargar
la foto de una incidencia.

![Descargar una foto de integridad](diagramas/us-16/descargar-foto.png)

Las fotos no tienen dirección pública: se descargan por una vista que pide sesión
de apoyo o de administración (`puede_consultar`).

### Revisar las incidencias de los check-outs (US-13)

El administrador ve los mismos check-outs con incidencias en Configuración →
Check-out → Incidencias, con el detalle de cada uno y su PDF. El PDF está
disponible cuando terminan los 10 minutos para corregir el check-out, porque
hasta entonces el reporte puede cambiar.

![Revisar las incidencias](diagramas/us-13/ver-incidencias.png)

### Bloquear la sala en unas fechas (US-17)

`BloqueoForm` decide qué campos valen según el modo (todo el día, un bloque o
varios días) y rechaza el pasado y lo que no deja nada por bloquear, que es
también lo que frena un doble clic. Las reglas solo del panel viven en el
formulario y no en el modelo, para poder corregir una fila vieja desde la
administración de Django.

![Bloquear la sala en unas fechas](diagramas/us-17/bloquear.png)

Para saber a quién le quita la sala, agenda pregunta por la señal
`pedidos_vivos` en vez de importar a quien tiene las solicitudes, porque
`solicitudes` depende de agenda y no al revés. Contesta `solicitudes` con las
pendientes y las aceptadas sin cancelar de esas fechas. La primera vez no se
guarda nada si hay afectadas (AC4): se muestran, y al confirmar el navegador
devuelve sus códigos. Si ya no coinciden, se vuelven a mostrar antes de avisar a
nadie.

![Revisar las solicitudes afectadas](diagramas/us-17/revisar-afectadas.png)

Al guardar, agenda anuncia lo confirmado con la señal `horario_quitado`, dentro de
la misma transacción, y `services.liberar` de `solicitudes` rechaza las pendientes
y cancela las aceptadas. Los correos salen con `transaction.on_commit`, así un
bloqueo que no alcanzó a guardarse no avisa.

Cada rechazo genera un correo. Las reservas canceladas se agrupan en un
correo por persona.

![Liberar las solicitudes y avisar](diagramas/us-17/liberar-solicitudes.png)

### Levantar un bloqueo (US-17)

Levantar no borra la fila: la marca con quién, cuándo y por qué (AC5 y AC6), y
`vigentes()` deja de contarla. Es un `UPDATE` condicionado a que siga vigente,
para que dos administradores levantando el mismo bloqueo a la vez no pisen el
registro del primero.

![Levantar un bloqueo](diagramas/us-17/levantar.png)

### Ver una semana con sus bloqueos (US-17)

La vista semanal tiene fechas porque desde ahí se bloquea un bloque en una
fecha y se puede cambiar la jornada solo para esa semana. Cada columna raya los
bloques que algún bloqueo deja fuera en su fecha, con la misma regla `cubre()`
que usa el resto del sistema.

![Ver una semana con sus bloqueos](diagramas/us-17/ver-semana.png)

Un sábado o domingo, sin fecha en la dirección, la vista abre la semana que
viene, porque la rejilla es de lunes a viernes.

### Pedir la sala con una sanción vigente (US-10)

`solicitar` y `solicitar_area` preguntan primero por `Usuario.sancion_vigente`,
antes que por la unidad. Con una sanción vigente devuelven
`solicitudes/sancionado.html` con el motivo y desde cuándo se puede volver a
pedir, también ante un POST de cualquier paso. `guardar_solicitud_completa`
repite la pregunta dentro de una transacción con bloqueo de la cuenta, para el
POST que llegue sin pasar por la vista y para que una sanción concurrente no
quede por detrás de la solicitud.

![Pedir la sala con una sanción vigente](diagramas/us-10/solicitar-sancionado.png)

Fuente: [diagrama de secuencia en
PlantUML](diagramas/us-10/solicitar-sancionado.puml).

La vigencia se calcula al leer, contra `timezone.localdate()` en America/Santiago:
rige desde `inicio` hasta las 23:59 de `termino`, ambos incluidos, y al día
siguiente la consulta ya no la encuentra. No hay tarea programada que la apague.
La franja de aviso es un include de `solicitudes/_base.html`, así que sale en
todas las páginas del solicitante con la misma consulta.

La sanción solo impide pedir, según la lectura del 20/10 de AC6, que falta
confirmar con el cliente (ADR-10-02). Las reservas ya aceptadas y las solicitudes
en revisión siguen su curso, así que crear una sanción no las cancela.

### Levantar una sanción (US-10 y US-12)

El administrador las levanta desde la pestaña **Sanciones** del panel, en el
listado o en el detalle de la persona. Como en los bloqueos de US-17, levantar
no borra la fila: la marca con quién, cuándo y por qué con un `UPDATE`
condicionado a que siga vigente. Desde US-12 la vista es de `uso` (ver Ver el
historial de sanciones e incidentes), y antes de avisar pregunta si a la persona
le queda otra sanción vigente: si le queda, el aviso dice hasta cuándo sigue sin
poder pedir, en vez de «Ya puede solicitar la sala».

![Levantar una sanción](diagramas/us-12/levantar-sancion.png)

### Ver el historial de sanciones e incidentes (US-12)

La pestaña **Sanciones** cuenta check-outs, y `personas` no puede importar
`uso`, así que la vista y su consulta viven en `uso` (`uso.views.sanciones` y
`uso.services.historial_personas`). Conserva la dirección y el nombre de US-10,
`/configuracion/sanciones/` y `panel_sanciones`.

Un **incidente** es cada pregunta del check-out respondida «No». No tiene tabla:
US-20 guarda una fila de `uso_fotointegridad` por cada «No», así que contarlas
es contar los «No» sin leer el JSON de `uso_checkout`. Esa definición está solo
en `uso.services.incidentes()`, para cambiarla en un lugar si el equipo decide
otra. Una **inasistencia** tampoco es una fila: `Solicitud.objects.inasistencias()`
escribe en SQL la regla de `estado_clave` y `cancelar_cuenta_inasistencia`
(US-03): aceptada que llegó a su día sin confirmar, cancelada desde el lunes de su
semana, o confirmada con ausencia en el check-out de todos sus bloques (US-15
AC6). La ausencia cuenta cuando vencen los 10 minutos para corregir el check-out
y se busca con `Exists`: una reserva de varios bloques es una sola inasistencia.

![Ver el historial de sanciones e incidentes](diagramas/us-12/ver-historial.png)

Al abrir el detalle, la vista comprueba que la persona tenga historial de solicitante
y ordena sus incidentes, inasistencias y sanciones por fecha.

![Consultar los antecedentes de una persona](diagramas/us-12/detalle-persona.png)

La página es una sola consulta, tenga las filas que tenga: los conteos, la
sanción vigente, su estado y las unidades son subconsultas correlacionadas y no
JOIN. Filtrar por unidad sí hace JOIN con `personas_usuario_areas`, pero una
persona está a lo más una vez en cada unidad y los conteos no pasan por ese JOIN,
así que no se repite nadie ni se inflan los números. El orden es por incidentes
y luego por `id`, para que la paginación no repita filas. Con el COUNT del
paginador, `Parametros`, la unidad del filtro y sus opciones, más la sesión, son 7
consultas fijas. Los filtros van por GET y htmx pide solo la tabla, como en el
historial de US-11.

El estado de la sanción de cada persona es **vigente** si tiene una; si no, el
de su última sanción por fecha de inicio, **levantada** o **terminada**, o **sin
sanción**. El listado marca, sin sancionar, a quien llega a
`inasistencias_para_sancion` desde el inicio de su última sanción: la sanción
automática espera la decisión del cliente (AC8, ADR-12-01). El detalle junta incidentes,
inasistencias y sanciones en una línea de tiempo, del más antiguo al más
reciente. La pregunta y la observación de cada incidente salen de la copia del
listado que guardó ese check-out, así que editar el listado después no cambia
lo que se preguntó entonces.

### Aplicar una sanción (US-12)

Desde el detalle de la persona. `personas.services.aplicar` es la única entrada
para crear una desde el código, para que la sanción automática la reutilice
cuando se decida. Guarda con `guardar_sancion`, la misma función que usa
`/admin/`. Las reglas están en `Sancion.clean()`, así que `/admin/`
también las cumple: motivo, término no anterior al inicio, inicio no futuro
(US-10) y que no se cruce con otra sanción no levantada de la misma persona, con
los dos extremos incluidos.

![Aplicar una sanción](diagramas/us-12/aplicar-sancion.png)

Antes de enviar el aviso, el servicio comprueba las fechas y guarda la sanción
dentro de la transacción.

![Validar y guardar la sanción](diagramas/us-12/guardar-sancion.png)

Revisar el cruce y guardar son dos pasos, y dos administradores a la vez
pasarían los dos la revisión. Por eso `guardar_sancion` bloquea primero la fila
de la persona (`SELECT … FOR UPDATE`): el segundo espera a que el primero confirme y
ya ve su sanción. Sin fechas, empieza hoy y termina en inicio + `dias_sancion` −
1, porque el día de término rige entero, hasta las 23:59: con 30 días desde el
3/11 termina el 2/12 y se vuelve a pedir el 3/12. El correo sale con
`avisar_al_confirmar`, cuando la transacción ya quedó guardada.

Una `ExclusionConstraint` de PostgreSQL sobre `daterange(inicio, termino, '[]')`
con `levantada_en IS NULL` haría la misma regla en la base, también para el
shell. No se agregó: necesita la extensión `btree_gist`, y la migración, que
corre sola al arrancar el contenedor, fallaría si la base ya tiene sanciones
pisadas, que US-10 permitía. Está anotada como decisión abierta en
`docs/despliegue.md`.

### Editar el listado y registrar un check-out (US-20)

El código de esta funcionalidad está agrupado en `src/uso/checkout/`, con sus
plantillas en `src/uso/templates/uso/checkout/` y los recursos visuales en
`src/uso/static/uso/checkout/`.

El administrador prepara secciones y preguntas en el editor visual y las publica
con una revisión interna que no se muestra como número de versión. El servidor
valida la estructura y bloquea la configuración durante la publicación; una
edición desactualizada no sobrescribe cambios ajenos.

El check-out usa ese listado y valida en el servidor todas las respuestas, la hora
de salida y las evidencias: cada **No** exige una observación de al menos 10
caracteres y una foto válida de hasta 5 MB. Las más pesadas se achican en el
navegador antes de enviarlas. La fotografía final se reduce además en el servidor
a 1920 px por lado (`optimizar_foto_general`); las de integridad se guardan como
llegan. Se bloquean el ticket y el listado durante el envío
para evitar duplicados y comprobar la revisión vigente. Cada reporte guarda una
copia del listado respondido para conservar el historial.

Antes del listado se valida asistencia. Si no asistió, se crea un registro sin
preguntas, fotografías ni hora de salida, y el reporte informa inasistencia en
vez de afirmar que se revisó la integridad. Si asistió, se aplica la validación
completa del formulario y sus evidencias.

La pestaña Check-out es la última de Configuración, después de Reglas. El editor
distingue los controles de orden, la creación de preguntas dentro de una sección y
la creación de nuevas secciones. La vista previa abre el borrador sin publicarlo y
permite probar las validaciones sin guardar reportes ni fotografías.

Cada incumplimiento recopila su observación y foto, sin recomendaciones por
pregunta. `RespuestaCheckout` permite consultar únicamente `cumple=False`
mediante `casos_falta_integridad()`. Las observaciones y fotografía final son
obligatorias en reportes nuevos; las recomendaciones generales del cierre son
opcionales. La revisión interna previene sobrescrituras y las descargas de
imágenes requieren sesión autorizada.

El autor puede modificar el registro hasta 10 minutos después de su creación.
La vista y el servicio comprueban el plazo con bloqueo de fila; abrir el formulario
antes no permite guardar después del límite. Se conservan el listado original,
las fotos no reemplazadas y un historial de correcciones. La interfaz muestra
Editado, autor y fecha. El plazo no se reinicia al modificar.

![Corregir un check-out durante 10 minutos](diagramas/us-20/asistencia-edicion.png)

Al guardar, el servicio vuelve a comprobar el plazo y conserva el estado anterior,
incluso si la corrección cambia la asistencia.

![Guardar la corrección del check-out](diagramas/us-20/guardar-correccion.png)

Dentro de Configuración → Check-out, Formulario, Historial e Incidencias separan
la edición del listado, la consulta de registros completados y la revisión de los
que tienen incumplimientos (US-13). El historial muestra dos
meses calendario por fecha de registro, con semanas de lunes a domingo y días
descendentes. Cada fila indica solicitante, fecha, bloque, autor y si tiene
incumplimientos. Su PDF incluye el formulario completo y sus evidencias, y exige
administración y pertenencia a la misma ventana de consulta. Se puede descargar
cuando terminan los 10 minutos de corrección; antes responde `403`. La generación es
en memoria; no se borran registros ni se crea una copia pública del documento.

![Consultar el historial de check-outs y su PDF](diagramas/us-20/historial-pdf.png)

Al pedir el PDF desde el historial, la vista vuelve a revisar la antigüedad
del registro y el plazo de corrección.

![Descargar el PDF del historial](diagramas/us-20/descargar-pdf.png)

El historial y la vista de incidencias usan el mismo generador. Desde Incidencias
se omiten el autor y la fecha de la corrección.

![Generar el PDF del check-out](diagramas/us-20/generar-pdf.png)

La preparación de preguntas y evidencias para pantalla y PDF se comparte en
`resumen_respuestas()`. La condición de incumplimiento reside en
`RespuestaCheckoutQuerySet.faltas_integridad()` y los permisos de consulta
comunes en `puede_consultar()`. La [revisión técnica de US-20](revision-us-20.md)
detalla las duplicaciones retiradas, las referencias verificadas y los elementos
de compatibilidad que se conservan.

![Editar, probar y publicar el listado](diagramas/us-20/editar-checkout.png)

Antes de publicar, el administrador puede probar la asistencia y las preguntas
con las mismas validaciones del check-out.

![Probar el listado sin publicar](diagramas/us-20/probar-listado.png)

Al confirmar la publicación, la vista compara la revisión del borrador con la
guardada para evitar que un administrador sobrescriba los cambios de otro.

![Publicar el listado](diagramas/us-20/publicar-listado.png)

Este diagrama llega hasta que el listado queda publicado. Lo que hace después el
personal de apoyo con él está en
[Check-out de un bloque terminado](#check-out-de-un-bloque-terminado-us-14) y en
[Completar el checklist](#completar-el-checklist-de-cierre-de-la-sala-us-15).

### Ver los indicadores de uso (US-18)

La pestaña **Indicadores** de Configuración es de solo lectura: cada indicador
se calcula al pedir la página, sin tablas propias ni caché. Vive en `uso`, como
Sanciones (US-12), porque necesita la agenda, las solicitudes y el check-out.
Las definiciones están en [indicadores-us-18.md](indicadores-us-18.md) y las
decisiones en
[adr-us-18](adr/adr-us-18-indicador-visual-de-ocupacion.md).

![Ver los indicadores de uso](diagramas/us-18/ver-indicadores.png)

El diagrama sigue lo que `uso.indicadores` le pide a los demás. Las reglas que
ya existen no se repiten: el estado de una solicitud y si se canceló tarde los
responde `solicitudes`, qué alcanza un bloqueo lo responde `agenda` y qué es un
incidente lo dice `uso.services`. Los indicadores que se calculan en memoria con
esas filas, como el flujo, la presión de demanda o la tabla de Unidades, no se
dibujan porque no le piden nada a nadie.

La oferta es la que hubo en cada fecha, no la de hoy: los bloques vigentes ese
día menos los que alcanzó un bloqueo (ADR-G-34). La comparación vuelve a leer
el período en vez de usar las primeras filas, porque puede ir cortado en los
días transcurridos (ADR-18-21).

La página hace a lo más 19 consultas, 20 con una unidad elegida, tenga las
solicitudes que tenga: las del diagrama y tres de la sesión, el usuario y su
rol. Si un período no tiene solicitudes, no se piden sus tickets.

### Filtrar y ordenar los indicadores (US-18)

Aplicar los filtros, elegir un atajo y ordenar la tabla de Unidades son el mismo
`GET`, y los tres vuelven a calcular todo. Un filtro que no sirve no deja la
pantalla vacía: se ve el mes en curso con el error marcado.

![Filtrar y ordenar los indicadores](diagramas/us-18/filtrar-indicadores.png)

La unidad no filtra todo: la tasa de conflicto y la tabla de Unidades necesitan
las solicitudes de todas (ADR-18-12). Por eso el cálculo las lee completas y
separa las de la unidad en memoria. Sin JavaScript, el formulario y los enlaces
cargan la página completa. El recuadro del mapa de presión, al pasar el cursor,
es solo del navegador (`indicadores.js`) y no llama al servidor.

## Estructura

### Arquitectura

La aplicación es un monolito Django, modular y en tres capas: presentación,
dominio y persistencia. Cada app tiene su vista en presentación y sus modelos y
servicios en dominio, y cada vista queda sobre su app. MTV cruza dos capas: la
View y la Template están en presentación, y el Model en dominio. Entre las apps,
cada flecha es un import que está en el código, y su rótulo dice qué se usa del
otro lado. Lo punteado está planificado: el feed iCal y el aviso a Teams.

![Arquitectura](diagramas/estructura/arquitectura.png)

Las dependencias van en una sola dirección: `uso` usa a `solicitudes`, que usa a
`agenda`, que usa a `configuracion`. `personas` solo usa a `configuracion` y a
`notificaciones`, que no dependen de nadie. `agenda` no importa a `solicitudes`:
para saber qué solicitudes pierden su horario le pregunta por la señal
`pedidos_vivos`, y con `horario_quitado` le anuncia lo que se confirmó (ver
[Bloquear la sala en unas fechas](#bloquear-la-sala-en-unas-fechas-us-17)). Las FK a
`personas_usuario` desde `agenda` y `configuracion` no se dibujan, porque se
escriben como texto (`settings.AUTH_USER_MODEL`) y no importan el modelo.

El servicio `tareas` es otro contenedor con la misma imagen: cada hora corre
`recordar_confirmaciones` (US-03). Las fotos del check-out no van a la base, sino
a `MEDIA_ROOT`, que es un volumen propio.

### Modelo de datos

Los cuatro recuadros agrupan los modelos por aplicación. La imagen resume las columnas principales. Omite las claves de auditoría y los dos campos de vigencia de Bloque descritos debajo. Las relaciones de muchos a muchos de `Usuario` y `Bloque`
con `Area` se dibujan sin las tablas intermedias.

![Modelo de datos](diagramas/estructura/modelo-datos.png)

| Marca | Significado |
|---|---|
| `PK`, `FK` | Clave primaria y clave foránea |
| Dos barras | Exactamente uno |
| Círculo y barra | Cero o uno |
| Círculo y pata de gallo | Cero o más |
| Barra y pata de gallo | Uno o más |
| `0..4` | Hasta cuatro acompañantes por solicitud, sin contar al solicitante |

El lazo de `Solicitud` corresponde a `asignada_a_id`. Si dos solicitudes
compiten por un bloque, la que pierde puede apuntar a la que se lo adjudicó.

El modelo completo también incluye las claves de auditoría, los registros de
cambios, los parámetros, la tabla `FormularioCheckout` y las tablas de Django.

#### Vigencia de los bloques

La [migración 0007](../src/agenda/migrations/0007_vigencia_de_bloques.py) incorporó estos campos a `agenda_bloque`. La vigencia determina qué horarios formaban parte de la jornada en la fecha consultada.

| Campo | Tipo | Regla |
|---|---|---|
| `vigente_desde` | `date` obligatorio | Primer día incluido. |
| `vigente_hasta` | `date` opcional | Primer día excluido. Queda vacío mientras el bloque esté activo. |

Por ejemplo, un bloque vigente desde el 1 de marzo hasta el 15 de marzo puede aportar horas hasta el día 14 inclusive, según su día de la semana y los bloqueos. El día 15 ya queda fuera de la oferta. El [modelo de Bloque](../src/agenda/models.py) exige una fecha de término al desactivarlo.

La migración asigna a los bloques preexistentes la fecha de migración como inicio y cierra ese mismo día los que estaban inactivos. Al interpretar los indicadores, considera que esa operación no reconstruye la oferta de fechas anteriores.

#### Modelo completo

La copia de `relaciones-bd.puml` del repositorio aún omite los dos campos de vigencia. El script `generar_relaciones.sh` lee las tablas, columnas y claves foráneas de la base de desarrollo. Para obtener el esquema con la migración 0007 aplicada, ejecuta estos comandos desde la raíz del repositorio.

```sh
docker compose -f docker-compose.yml -f docker-compose.desarrollo.yml up -d db
docker compose -f docker-compose.yml -f docker-compose.desarrollo.yml run --rm web python manage.py migrate
docs/diagramas/estructura/generar_relaciones.sh
plantuml -tpng docs/diagramas/estructura/relaciones-bd.puml
```

El modelo completo muestra la base y no los modelos: lo que Django valida y la
base no (como que una sanción no empiece en el futuro) no aparece. Las reglas que sí
están en la base, como `sancion_termina_despues_de_empezar`, se ven en la
estructura exportada (ver "Exportar la estructura" en `docs/despliegue.md`).

## Protocolo QA

Resume en cuatro fases cómo se comprueba que el sistema cumple los criterios de
sus historias. Cada fase dice qué pregunta responde, lo más importante de su
protocolo, quién la hace y el documento que la detalla.

![Protocolo QA](diagramas/qa/protocolo-qa.png)

| Si la duda es sobre | Fase | Documento |
|---|---|---|
| Qué se prueba y cómo se eligen los casos | 1. Escribir | [qa-1](tests/qa-1-escribir-casos-de-prueba.md) |
| Cómo se mide y de dónde sale el puntaje | 2. Medir | [qa-2](tests/qa-2-medir-y-generar-el-informe.md) |
| Cómo se sabe si un problema es real | 3. Analizar | [qa-3](tests/qa-3-escribir-el-informe-de-conclusiones.md) |
| A quién le llega cada hallazgo | 4. Repartir | [qa-4](tests/qa-4-consumir-los-informes-de-conclusiones.md) |
| Quién corrige y cuándo se vuelve a medir | Entre una vuelta y otra | [qa-5](tests/qa-5-trabajo-entre-ciclos.md) |

El diagrama evita los términos de los documentos: «falsa alarma» es ahí un falso
positivo, «puntaje» es la salud y «falta decidir» es un ADR.
