# Diseño del dashboard de US-18

Cómo se ve y se lee el dashboard de US-18 núcleo (AC1 a AC7), reorganizado por
etapas del flujo (ADR-18-14). La revisión visual se hizo en escritorio
(1440 px), intermedio (820 px) y celular (375 px). No cambia ninguna otra
pantalla. Los indicadores se definen en
`docs/indicadores-us-18.md` y las decisiones están en `docs/adr/adr-us-18-indicador-visual-de-ocupacion.md`.

## Lo que se reutiliza del sistema

Lectura de `docs/estilo.md`, `static/css/marca.css`, `base.css`, `panel.css` y
la pestaña Sanciones (`uso/static/uso/sanciones.css`), que es la pantalla del
administrador más parecida.

| Pieza | De dónde sale | Uso en el dashboard |
|---|---|---|
| Cascarón | `panel.html`: banda naranja, riel de pestañas, `.panel` de 74 rem | Una pestaña nueva, **Indicadores**, después de Sanciones. Es la única línea que se agrega a `panel.html`. |
| Tipografía | Montserrat Bold en títulos, Roboto en el resto; escala de `--txt-*` | Título de pantalla `h2` a `--txt-lg`; títulos de gráfico `h3` a `--txt-base`; tablas y leyendas a `--txt-sm` y `--txt-xs`. |
| Rótulos | En minúscula, sin `text-transform` | Igual en ejes, leyendas y encabezados de tabla. |
| Botones y campos | `.btn`, `.btn.principal` y los campos de `base.css` | Los filtros. Un solo `.btn.principal` en la pantalla: **Aplicar**. |
| Filtros | `.filtros` y `.filtro` de Sanciones (historial de US-11) | La misma rejilla y las mismas medidas, copiadas en `indicadores.css` para no depender de `sanciones.css`. |
| Tablas | `.tabla` de Sanciones | La vista de tabla de cada gráfico y el desglose de estados. |
| Marco | `.marco` de `base.css`: solo lo que contiene datos lleva marco | Cada gráfico va en un `.marco`. |
| Vacío | `.vacio` | "Sin solicitudes en el período." y equivalentes. |
| Altura de control | `--alto-control`: 36 px con mouse, 44 con el dedo | Filtros y botones. |
| Recarga con htmx | `.htmx-request { opacity: .6 }` de Sanciones | Al cambiar un filtro, los gráficos se quedan visibles a 0,6 de opacidad hasta que llega la respuesta: sin esqueletos ni saltos. |
| Cifras | `.cifra`, `.numero` con `tabular-nums` | Solo en columnas. La cifra principal usa dígitos proporcionales. |
| Título de pestaña | El de la pantalla, no el del panel | `Indicadores · Configuración`. |

Los gráficos se construyen con HTML y CSS servidos por Django, sin bibliotecas
nuevas. htmx recarga al cambiar un filtro y Alpine muestra los tooltips, con lo
que ya trae `base.html`.

## Paleta (ADR-18-07)

Todos los colores salen de variables de `marca.css` con `var()` y
`color-mix()`, en `uso/static/uso/indicadores.css`. Para el dashboard se
agregó a `marca.css` una sola variable, `--azul-profundo` (`#006699`), un
color del manual de marca que no tenía variable. Va en la sección "Solo
gráficos" y no se usa en el resto del sistema. Cada grupo se validó con un
script, con y sin daltonismo simulado.

### Flujo de solicitudes: avanza, sale, en curso

Lo que avanza a la etapa siguiente va en tinta y lo que sigue en curso en gris
(ADR-18-10). Cada salida lleva el color de **quién la causó**, en tres familias,
y solo con colores del manual: ninguna mezcla. Dentro de una familia, el tono
más claro va para la salida menos frecuente o menos grave.

| Familia | Estados | Token | Origen | Hex |
|---|---|---|---|---|
| Avanza | Aprobadas, confirmadas, usadas | `--flujo-avanza` | `--tinta` | `#2a4451` |
| La validación no la aprobó | Vencida sin resolver | `--salida-rechazo` | `--alerta` | `#954f72` |
| | Rechazada por conflicto | `--salida-conflicto` | `--rol-validacion` (320 C): la resuelve la validación al aprobar otra solicitud del bloque | `#0097a6` |
| Liberó la sala a tiempo | Retirada, cancelada a tiempo | `--salida-liberada` | `--azul-profundo` (manual) | `#006699` |
| | Cancelada por la administración | `--salida-administracion` | `--info` | `#68abc2` |
| Desperdició la sala o se rechazó | Cancelada tarde, no asistió (ADR-18-17); rechazada, que no cuenta en la capacidad desperdiciada porque no llegó a aprobarse | `--salida-desperdicio` | `--marca` (021 C), como la presión alta | `#e15200` |
| | No confirmada | `--salida-no-confirmada` | `--precaucion` | `#e3994c` |
| En curso | Pendiente, por confirmar, por venir | `--flujo-en-curso` | 55 % `--borde`, 45 % `--tinta` | `#8b9497` |
| | Confirmada sin check-out aún | `--flujo-sin-registro` | el gris con trama: no se sabe cómo terminó | |

Por qué cambió la primera paleta:

- Agrupaba por tipo de salida, no por la fila: en el compromiso, la no
  confirmada y la cancelada tarde tenían el mismo naranjo, y las tres
  cancelaciones el mismo turquesa. En una fila no se distinguían.
- El turquesa (320 C) es el color del rol de validación. En el flujo
  significaba cancelación. Ahora marca solo el conflicto, que resuelve la
  validación.
- El naranjo oscuro de "no asistió" (`#8f4c24`) era una mezcla que no está en
  el manual y se leía como café.
- Ahora el naranjo significa lo mismo en todo el dashboard: algo que hay que
  mirar. Es la capacidad desperdiciada en el flujo y la sala disputada en el
  mapa, y la rechazada en la primera etapa.
- Rechazada y vencida sin resolver intercambiaron colores a pedido del
  usuario: la rechazada en naranjo y la vencida en ciruela.

Validación con el script de la paleta, por vecinos y en el orden de cada fila
(el de `ESTADOS`):

- **Solicitud** (conflicto en turquesa, rechazada en naranjo, retirada en
  azul profundo, vencida sin resolver en ciruela, pendiente en gris): pasa con
  visión normal (peor ΔE 17,7). Con daltonismo, el azul profundo de la
  retirada y el ciruela de la vencida quedan a ΔE 6,3 (protan), en la banda
  de 6 a 8 que se admite con un segundo código: los separa un hueco y cada uno
  lleva su nombre en la lista.
  - Se probaron los otros colores del manual para el conflicto. El ciruela
    al 55 % no está en el manual. `#516e80` se confunde con el ciruela con
    daltonismo (ΔE 3,0). Los verdes pasan, pero se leen como algo bueno.
    `#dbd5d0` se confunde con la pista.
  - El conflicto va primero para que el turquesa no quede junto al azul
    profundo (ΔE 14,6 con visión normal).
- **Compromiso** (cancelada tarde, no confirmada, administración, a tiempo,
  por confirmar): pasa con daltonismo (peor ΔE 11,3). Con visión normal, los
  dos naranjos quedan a ΔE 14,8, justo bajo el mínimo de 15. Se acepta porque
  los separa un hueco y cada uno lleva su nombre en la lista.
- **Uso** (no asistió, por venir, sin check-out aún): pasa. La trama distingue
  la confirmada sin check-out aún de la por venir, que tienen el mismo gris.
- Por el orden de cada fila, el azul claro nunca queda junto al gris (ΔE 7,9),
  el azul profundo nunca toca la tinta (ΔE 13,8) y el turquesa nunca toca el
  azul profundo.
- El azul claro y el naranjo claro quedan bajo 3:1 sobre blanco. Se
  acepta porque cada salida lleva su nombre y su cifra al lado, y está en "Ver
  tabla".
- La tinta y los grises quedan fuera del chequeo categórico: no son
  categorías, sino lo que avanza y el contexto.
- Se revisó con una maqueta de todas las salidas a la vez, con cifras
  ilustrativas: ningún período de la base de desarrollo tiene todos los
  estados.

### Etapas anidadas: ordinal

Ocupación (asignada ⊇ confirmada ⊇ usada sobre lo ofrecido) y tabla de Unidades
(solicitadas ⊇ aprobadas ⊇ usadas). Un solo tono, de claro a oscuro: la
etapa más avanzada es la más oscura.

| Token | Origen | Hex |
|---|---|---|
| `--etapa-pista` | 8 % `--tinta` | `#eef0f1` |
| `--etapa-1` | 40 % `--tinta` | `#aab4b9` |
| `--etapa-2` | 70 % `--tinta` | `#6a7c85` |
| `--etapa-3` | `--tinta` | `#2a4451` |

Validación ordinal: luminosidad monótona, pasos de ΔL ≥ 0,06, extremo claro ≥ 2:1
y un solo tono.

### Presión de demanda: divergente alrededor de 1

Bajo 1 sobra sala (turquesa); sobre 1 se disputa (naranjo). El medio es neutro y
sin tono. Tres pasos por brazo, iguales en los dos.

| Clase | Presión | Token | Hex |
|---|---|---|---|
| Baja 3 | < 0,33 | `--presion-baja-3` (75 % 320 C, 25 % tinta) | `#0b8291` |
| Baja 2 | 0,33 a 0,67 | `--presion-baja-2` (320 C) | `#0097a6` |
| Baja 1 | 0,67 a 0,9 | `--presion-baja-1` (60 % 320 C) | `#66c1ca` |
| Equilibrio | 0,9 a 1,1 | `--presion-media` (60 % `--borde`) | `#e9e6e3` |
| Alta 1 | 1,1 a 1,5 | `--presion-alta-1` (60 % 021 C) | `#ed9766` |
| Alta 2 | 1,5 a 2 | `--presion-alta-2` (021 C) | `#e15200` |
| Alta 3 | ≥ 2 | `--presion-alta-3` (75 % 021 C, 25 % tinta) | `#b34f14` |
| Sin oferta | — | `--sin-oferta`: trama a 45° de `--borde` | — |
| Poca oferta | — | El color de su clase al 40 % sobre `--superficie`, con borde punteado de 1 px en `--tinta` | — |

Cada brazo pasó la validación ordinal. Las celdas no llevan números: el valor
está en el tooltip y en la tabla.

## Estructura

Una columna de lectura dentro de `.panel`, con las secciones en el orden del
flujo (ADR-18-14). Cada sección lleva un título `h3` con un filete debajo, y sus
tarjetas llevan `h4`. Una sección sin indicadores no se muestra: hoy son
Resumen, Demanda y Unidades.

1. **Cabecera** (AC5, AC6)
   - `h2` "Indicadores de uso".
   - Los filtros en una fila: Desde, Hasta, Unidad (todas por defecto) y
     Aplicar. Debajo, tres atajos: Mes en curso, Mes anterior, Últimos 3
     meses. Los filtros afectan todo lo que está debajo y conservan el orden
     de la tabla de Unidades.
   - Una línea de metadatos en `--tinta-suave`: período, hora del cálculo,
     último check-out y cobertura del check-out.
2. **Resumen**
   - **Flujo de solicitudes** (AC3), a todo el ancho, como una cascada: una
     fila por etapa (creadas, aprobadas, confirmadas), separadas por un filete.
     Cada fila lleva lo que entra a la etapa en Montserrat de 24 px, una barra
     de 16 px y, a la derecha, la tasa de paso con su n.
     - Las tres barras están sobre la misma pista, a la escala de las creadas.
       Cada barra suma lo que avanza, las salidas y lo que sigue en curso, y la
       fila siguiente mide lo que avanzó: la pérdida de cada etapa se compara
       como un largo sobre una base común.
     - Bajo la barra, las salidas y lo que sigue en curso con su cifra; los
       estados en cero se omiten. Lo que avanza no se repite, porque es la
       cifra de la fila siguiente. Solo la última fila lo nombra: "Usadas 131".
     - Antes eran cuatro pasos en columnas. El cuarto, "Usadas", no tenía
       etapa después: su cifra repetía la lista de "Confirmadas" y su barra
       no tenía rótulo. Las barras de cada columna medían unos 250 px y una
       salida de 18 quedaba en una astilla; ahora usan el ancho de la tarjeta.
     - Se descartó un Sankey: el flujo no se ramifica ni se junta, solo pierde
       en cada etapa. Además, lo que sigue en curso se vería como una cinta que
       sale, contra ADR-18-10, y las salidas chicas quedarían ilegibles.
     - "Ver tabla" abre todos los estados de cada etapa, también los que
       están en cero, con su porcentaje de lo que entra.
   - **Comparación con el período anterior** (US-18b): en gris y en
     `--txt-xs`, bajo las creadas ("+24 (+27 %)"), junto a cada tasa de paso
     ("+8 pp") y bajo la ocupación. En el período en curso dice "a la fecha":
     compara solo los días transcurridos, y la cifra grande es del período
     completo. El recuadro dice qué tramos se compararon y el valor anterior.
   - **Ocupación** (AC1), a todo el ancho: la usada como cifra principal a la
     izquierda y, a la derecha, la barra con las tres etapas superpuestas
     sobre la pista de lo ofrecido y su leyenda.
3. **Demanda**:
   - **Demanda y uso por semana o por mes** (US-18c), a todo el ancho:
     columnas anidadas como la barra de etapas de Unidades, las horas de uso
     en tinta dentro de las solicitadas en gris claro. Sobre la columna más
     alta, su valor en horas; las cifras de cada tramo están en "Ver tabla".
     Un tramo incompleto va más tenue y con borde punteado. En el celular se
     rotula uno de cada tres tramos.
   - **Tasa de conflicto** (ADR-18-15) y **anticipación del envío**
     (ADR-18-20), en dos tarjetas de media fila bajo el mapa, con el mismo
     formato que las de Compromiso y uso: la cifra, la línea con su
     explicación y una barra por grupo. En el conflicto, los bloques pedidos
     por dos o más solicitudes van en naranjo, como la presión alta.
   - El mapa de presión (AC4), como en la versión anterior.
   - El mapa es una `<table>`: filas de hora y columnas de día. Cada celda
     pintada según su clase, con 2 px de hueco.
   - Las tres celdas de mayor y menor presión llevan un anillo de 2 px en
     `--tinta`. Al lado del mapa, dos listas, "Mayor demanda" y "Menor
     demanda", con el día, la hora y la presión.
   - La leyenda de la escala va debajo: las siete clases y las muestras de
     "sin oferta" y "poca oferta".
   - Las filas parten en la jornada mínima y se alargan a toda hora con oferta
     o demanda en el período (ADR-18-04).
4. **Compromiso y uso** (US-18b): dos tarjetas de media fila. La tasa de
   confirmación y la de asistencia no se repiten: ya están en el flujo.
   - **Capacidad desperdiciada** (ADR-18-17): el porcentaje como cifra
     principal y, debajo, las horas desperdiciadas sobre las aprobadas. Una
     barra por causa (no confirmada, cancelada tarde, no asistió), con el
     color de su salida en el flujo y su largo como parte del desperdicio.
     Las horas sin check-out aún no van en la lista, donde parecían una
     cuarta causa: el recuadro de la línea bajo la cifra las nombra.
   - **Anticipación de la cancelación** (ADR-18-20): la mediana, en horas o en
     días, y una barra en tinta por tramo con su cantidad.
   - Las explicaciones van en la línea bajo la cifra y no en la cifra: el
     subrayado punteado sobre 64 px pesaba más que el número.
5. **Unidades** (AC2, ADR-18-19): una tabla con una fila por unidad.
   - Solicitudes (un conteo, la única columna sin "h") y, en horas: horas
     solicitadas, horas aprobadas y horas de uso. Sin tasas (ADR-18-19).
     Entre el nombre y las cifras, la barra de etapas. En el celular, una
     tarjeta por unidad con las cuatro cifras en una fila.
   - Cada encabezado es un enlace con `?orden=`, que conserva los filtros y
     recarga con htmx. La columna ordenada lleva `aria-sort`, peso 500 y una
     flecha. La primera vez, las cifras se ordenan de mayor a menor y el
     nombre de la A a la Z; un segundo clic invierte el sentido. Por defecto,
     por horas aprobadas.
   - No se filtra por unidad (ADR-18-12). Con una unidad elegida, su fila se
     destaca y el resto pasa al gris de contexto.

### Estados vacíos y de carga

- Período sin solicitudes: el flujo y la tabla de Unidades muestran `.vacio`
  con "Sin solicitudes en el período.". La cabecera, los filtros y los títulos
  de sección siguen visibles.
- Período sin oferta: el mapa muestra todas las celdas con la trama y la
  ocupación dice "Sin horas ofrecidas en el período." en vez de una tasa.
- Tasas con n < 5: la cifra va en `--tinta-suave` y con "n = 3" al lado.
- Carga: el contenido anterior se queda a 0,6 de opacidad mientras htmx espera.

### Pantallas intermedias (48 a 64 rem)

- Cada fila de la cascada pone la cifra y la tasa en una línea y la barra
  debajo, a todo el ancho. La pista sigue siendo la misma en las tres filas.
- En la tabla de Unidades, un nombre largo pasa a la línea siguiente: con
  "Instituto de Electricidad y Electrónica y Automatización Industrial
  Aplicada" en una sola línea, la tabla ensanchaba la página a 820 px.

### Pantallas angostas (< 48 rem)

- Todo en una columna. La cascada queda como en pantallas intermedias.
- La ocupación pone la barra debajo de la cifra.
- El mapa conserva sus 5 columnas; si no cabe, se desliza dentro de su
  `.marco`, con la columna de horas fija.
- La tabla de Unidades pasa a una tarjeta por unidad: el nombre, la barra y
  las tres cifras con su rótulo encima. Los encabezados quedan como una fila
  de enlaces para ordenar.
- Los filtros usan la rejilla que se ajusta sola, como en Sanciones.

## Accesibilidad

- **Tabla equivalente:** cada gráfico tiene la suya, con los mismos valores.
  - El mapa de calor ya es una tabla: cada celda lleva su valor en texto
    oculto (`.sr-only`) y su encabezado de fila y de columna.
  - Flujo y ocupación: tabla en un `<details>` "Ver tabla", debajo del
    gráfico. Cada barra del flujo lleva además un `aria-label` con sus
    estados y cifras.
  - La tabla de Unidades ya tiene sus cifras en texto.
- **El color nunca va solo:**
  - cada estado del flujo lleva su nombre y su cifra;
  - las clases de presión tienen leyenda con texto;
  - el destacado de mayor y menor demanda tiene, además del anillo, sus listas
    con texto;
  - una tasa atenuada dice "n = 3".
- **Tooltips:** las celdas del mapa y las tasas de paso del flujo. En el mapa, al pasar el mouse
  aparece el valor primero, después el día, la hora y las horas pedidas y
  ofrecidas. El tooltip aporta, pero no es la única vía:
  - Las celdas no son paradas de tabulación (serían unas 55 antes de llegar
    a Unidades). Su valor está en el texto oculto de la celda, y el lector de
    pantalla lo lee al recorrer la tabla.
  - Excepción: cada tasa de paso del flujo (aprobación, confirmación,
    asistencia) explica cómo se calcula, con sus cifras ("232 de 286") y lo
    que queda fuera del denominador. Se abre con el mouse o con el foco del
    teclado; en el celular, al tocar la tasa. Es CSS, sin JavaScript, y la tasa
    la anuncia con `aria-describedby`. La tasa lleva un subrayado punteado
    para que se note que tiene algo debajo.
  - Las barras de la ocupación, del flujo y de Unidades no llevan tooltip:
    sus cifras ya están escritas al lado, en la leyenda, en "Ver tabla" o en
    las columnas de la tabla.
  - El tooltip se dibuja fuera del marco del mapa, fijo y dentro de la
    ventana, para que el desplazamiento lateral del mapa no lo recorte
    (`uso/indicadores.js`).
- **Texto:** las etiquetas y cifras usan `--tinta` y `--tinta-suave`, nunca el
  color de la serie. Las barras del flujo no llevan texto encima.
- **Movimiento:** sin animaciones de entrada. Con `prefers-reduced-motion` no
  cambia nada, porque no hay transiciones que quitar.
- **Colores forzados:** con `forced-colors`, las barras y los bloques conservan
  un borde de 1 px y la presión se lee en la tabla.

## Fuera de esta fase

La proyección (US-18f) se descartó (ADR-18-05). Un gráfico que se agregue
después usa esta misma paleta: las salidas conservan su color en cualquier
gráfico.

## Sección Validación de solicitudes (US-18d)

| Fila | Tarjetas |
|---|---|
| 1 | Tiempo de respuesta, a todo el ancho: la cifra a la izquierda y los tramos a la derecha, como Ocupación (`.cifra-al-lado`) |

- La tasa de aprobación no se repite: está en el flujo. Tampoco hay mapa de
  horas aprobadas, que repetiría el de presión (ADR-18-11), ni la cola, los
  bloqueos o los rechazos por conflicto en horas (ADR-18-06).
- **Tiempo de respuesta:** tramos de 1, 3 y 7 días, los mismos de la
  cancelación.

## Incidentes (US-18e)

- Una tarjeta a todo el ancho al final de Compromiso y uso, con la misma
  disposición que Tiempo de respuesta (`.cifra-al-lado`): el porcentaje de
  usos con algún incidente a la izquierda, y las barras por mes a la derecha,
  en columnas alineadas: mes, porcentaje, "de N usos", barra y "N incidentes",
  sin "Ver tabla". En el celular, el mes, el porcentaje y la base van en una
  línea, y la barra y los incidentes debajo.
- Las barras van en tinta. El mes en curso o cortado por el período va con la
  barra a media opacidad (`.barras li.incompleto`).
- Sin desglose por sección ni por pregunta (ADR-18-18).

## Niveles de alerta

El color cálido marca solo lo que es un problema por definición, nunca la
barra más grande, que puede ser la deseable (ADR-18-06, ADR-18-18).

| Nivel | Token | Dónde |
|---|---|---|
| Medio | `--precaucion` (`#e3994c`), el naranjo claro del manual | Tiempo de respuesta "3 a 7 días"; un mes de incidentes desde 15 % |
| Alto | `--marca` (`#e15200`) | Tiempo de respuesta "7 días o más"; cancelación "Menos de 1 día"; un mes de incidentes desde 25 % |

- El manual no tiene un amarillo puro: el verde oliva (`#aebe4c`) se leería
  como algo bueno, así que el nivel medio es el naranjo claro.
- Un tramo con nivel y sin casos queda en tinta, y un mes de incidentes con
  menos de 5 usos no se colorea.

