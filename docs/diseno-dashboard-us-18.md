# Diseño del dashboard de US-18

Fase 3 del plan: cómo se ve y se lee el dashboard de US-18 núcleo (AC1 a AC7).
No cambia ninguna otra pantalla. Los indicadores se definen en
`docs/indicadores-us-18.md` y las decisiones están en `docs/adr/US-18.md`.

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
`color-mix()`, en `uso/static/uso/indicadores.css`; `marca.css` no cambia. Cada
grupo se validó con un script, con y sin daltonismo simulado.

### Grupos de AC3: categóricos

| Orden | Grupo | Token | Origen | Hex |
|---|---|---|---|---|
| 1 | Aprobadas | `--serie-aprobadas` | `--exito` | `#aebe4c` |
| 2 | Rechazadas | `--serie-rechazadas` | `--alerta` | `#954f72` |
| 3 | Canceladas | `--serie-canceladas` | `--rol-validacion` (320 C) | `#0097a6` |
| 4 | Inasistencias | `--serie-inasistencias` | `--marca` (021 C) | `#e15200` |
| 5 | Sin resolver | `--serie-sin-resolver` | 55 % `--borde`, 45 % `--tinta` | `#8b9497` |

- Cada grupo se distingue de sus vecinos con visión normal y con daltonismo.
- El orden es fijo: junto al gris, el turquesa se confunde con él. El azul
  #006699 quedó descartado porque junto al ciruela se confunde con daltonismo
  y porque no es variable de la marca.
- "Sin resolver" es contexto: un gris sin tono, que el validador marca bajo el
  mínimo de croma a propósito.
- El verde queda bajo 3:1 sobre blanco. Lo compensan la leyenda, la cifra de
  cada grupo y la tabla, que siempre están.
- El ciruela ya significa "rechazada" en el resto del sistema y el verde,
  "éxito". El dashboard no contradice eso.

### Etapas anidadas: ordinal

Ocupación (asignada ⊇ confirmada ⊇ usada sobre lo ofrecido) y ranking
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

Una columna de lectura, de lo general a lo particular, dentro de `.panel`. Desde
48 rem hacia arriba, las filas con dos gráficos se reparten en dos columnas.

1. **Cabecera** (AC5, AC6)
   - `h2` "Indicadores de uso".
   - Una línea de metadatos en `--tinta-suave`: período ("1 al 31 de diciembre
     de 2026"), "calculado a las 10:42", "último check-out el 27/12 a las
     18:05" y "cobertura del check-out 92 % (n = 48)".
   - Los filtros en una fila sobre todos los gráficos: Desde, Hasta, Unidad
     (todas por defecto) y Aplicar. Al lado, tres atajos: Mes en curso, Mes
     anterior, Últimos 3 meses. Los filtros afectan todo lo que está debajo.
2. **Ocupación** (AC1) | **Distribución por estado** (AC3), lado a lado.
   - Ocupación: la usada como cifra principal (≥ 48 px, Montserrat), con
     "de N horas ofrecidas" debajo. Una barra sobre la pista de lo ofrecido,
     con las tres etapas superpuestas desde la misma base. A la derecha, la
     leyenda con la tasa y las horas de cada etapa.
   - Estados: barra segmentada alta (28 px) con los cinco grupos en el orden
     fijo, con su porcentaje dentro del bloque cuando cabe y una leyenda debajo.
     Más abajo, plegada en "Ver tabla" como la de la ocupación, la tabla de los
     12 estados agrupados, con su cantidad, su porcentaje y una barra fina sin
     texto en el color del grupo. Plegada, la tarjeta queda a la altura de la
     ocupación y no deja un hueco al lado.
3. **Presión de demanda** (AC4), a todo el ancho.
   - El mapa es una `<table>`: filas de hora y columnas de día. Cada celda pintada según su clase, con 2 px de hueco.
   - Las tres celdas de mayor y menor presión llevan un anillo de 2 px en
     `--tinta`. Al lado del mapa, dos listas, "Mayor demanda" y "Menor
     demanda", con el día, la hora y la presión.
   - La leyenda de la escala va debajo: las siete clases, de "sobra sala" a
     "se disputa", y las muestras de "sin oferta" y "poca oferta".
   - Las filas parten en la jornada mínima y se alargan a toda hora con oferta
     o demanda en el período, como la Jornada semanal (ADR-18-04).
4. **Ranking de unidades** (AC2), a todo el ancho.
   - Una fila por unidad, ordenadas por horas aprobadas: el nombre, la barra de
     etapas (solicitadas, aprobadas, usadas superpuestas) y, en columnas, las
     horas de cada etapa y la tasa de aprobación con su n.
   - No se filtra por unidad (ADR-18-12). Con una unidad elegida, su fila se
     destaca y el resto pasa al gris de contexto.

### Estados vacíos y de carga

- Período sin solicitudes: cada gráfico muestra `.vacio` con una línea, por
  ejemplo "Sin solicitudes en el período.". La cabecera y los filtros siguen
  visibles.
- Período sin oferta: el mapa muestra todas las celdas con la trama y la
  ocupación dice "Sin horas ofrecidas en el período." en vez de una tasa.
- Tasas con n < 5: la cifra va en `--tinta-suave` y con "n = 3" al lado.
- Carga: el contenido anterior se queda a 0,6 de opacidad mientras htmx espera.

### Pantallas angostas (< 48 rem)

- Todo en una columna.
- El mapa conserva sus 5 columnas; si no cabe, se desliza dentro de su
  `.marco`, con la columna de horas fija.
- En el ranking, la barra pasa debajo del nombre y las cifras van en una línea
  debajo de la barra.
- Los filtros usan la rejilla que se ajusta sola, como en Sanciones.

## Accesibilidad

- **Tabla equivalente:** cada gráfico tiene la suya, con los mismos valores.
  - El mapa de calor ya es una tabla: cada celda lleva su valor en texto
    oculto (`.sr-only`) y su encabezado de fila y de columna.
  - Ocupación y estados: tabla en un `<details>` "Ver tabla", debajo del
    gráfico.
  - El ranking ya es una lista con sus cifras en texto.
- **El color nunca va solo:**
  - los grupos llevan leyenda y nombre;
  - las clases de presión tienen leyenda con texto;
  - el destacado de mayor y menor demanda tiene, además del anillo, sus listas
    con texto;
  - una tasa atenuada dice "n = 3".
- **Tooltips:** solo las celdas del mapa lo tienen. Al pasar el mouse
  aparece el valor primero, después el día, la hora y las horas pedidas y
  ofrecidas. El tooltip aporta, pero no es la única vía:
  - Las celdas no son paradas de tabulación (serían unas 55 antes de llegar
    al ranking). Su valor está en el texto oculto de la celda, y el lector de
    pantalla lo lee al recorrer la tabla.
  - Las barras de la ocupación, de los estados y del ranking no llevan
    tooltip: sus cifras ya están escritas al lado, en la leyenda, en "Ver
    tabla" o en las columnas del ranking.
  - El tooltip se dibuja fuera del marco del mapa, fijo y dentro de la
    ventana, para que el desplazamiento lateral del mapa no lo recorte
    (`uso/indicadores.js`).
- **Texto:** las etiquetas y cifras usan `--tinta` y `--tinta-suave`, nunca el
  color de la serie. Dentro de un bloque de la barra segmentada, el porcentaje
  va a 20 px en negrita, como todo texto sobre `--marca` (docs/estilo.md):
  - en blanco sobre ciruela (5,8:1), naranjo (3,9:1), turquesa (3,5:1) y
    gris (3,1:1);
  - en `--tinta` sobre verde (5,0:1).

  Un bloque donde no cabe no lleva número; su valor queda en la leyenda, el
  tooltip y la tabla.
- **Movimiento:** sin animaciones de entrada. Con `prefers-reduced-motion` no
  cambia nada, porque no hay transiciones que quitar.
- **Colores forzados:** con `forced-colors`, las barras y los bloques conservan
  un borde de 1 px y la presión se lee en la tabla.

## Fuera de esta fase

La comparación con el período anterior, el embudo y las series en el tiempo son
de las historias derivadas (US-18b a 18f). Cuando lleguen, usan esta misma
paleta. La categórica admite hasta cuatro series de color más el gris de
contexto.
