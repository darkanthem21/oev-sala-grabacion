# Decisiones de US-18: Indicador visual de ocupación

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-18. El formato de las fichas, los estados, los tipos de decisión, el modo de cerrar un ADR y los números retirados están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-18-indicador-visual-de-ocupacion.md` |
| Fecha | 2026-12-28 |
| Decisiones generales que también la afectan | ADR-G-05 (inasistencia), ADR-G-14 (textos sin implementar), ADR-G-27 (en qué fase se lee la página), ADR-G-32 (cálculo de los indicadores), ADR-G-33 (lista de indicadores), ADR-G-34 (vigencia de los bloques), ADR-P-04 (fin de vigencia de un bloque) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-18-02 | "No asistió" como métrica propia | Interpretación | Implementado |
| ADR-18-03 | Las horas de ticket como unidad de medida | Diseño | Implementado |
| ADR-18-04 | Grilla de una hora con prorrateo | Diseño | Implementado |
| ADR-18-05 | Sin proyección de la demanda | Interpretación | Implementado |
| ADR-18-06 | Rechazo por conflicto según `asignada_a` | Interpretación | Implementado |
| ADR-18-07 | Paleta de gráficos del dashboard | Diseño | Implementado |
| ADR-18-08 | Qué cuenta como ocupación | Interpretación | Implementado |
| ADR-18-09 | Las unidades se miden en horas | Interpretación | Implementado |
| ADR-18-10 | Flujo de solicitudes por etapas | Interpretación | Implementado |
| ADR-18-11 | La demanda se mide por franja horaria en relación con la oferta | Interpretación | Implementado |
| ADR-18-12 | Alcance de los filtros por fecha y por área | Interpretación | Implementado |
| ADR-18-13 | Período y fecha de actualización en la cabecera | Interpretación | Implementado |
| ADR-18-14 | Secciones por etapa del flujo | Diseño | Implementado |
| ADR-18-15 | Tasa de conflicto por pares bloque-fecha | Interpretación | Implementado |
| ADR-18-16 | Tasa de confirmación con el plazo vencido | Interpretación | Implementado |
| ADR-18-17 | Capacidad desperdiciada | Interpretación | Implementado |
| ADR-18-18 | Usos con incidente | Interpretación | Implementado |
| ADR-18-19 | Una sola tabla de Unidades | Diseño | Implementado |
| ADR-18-20 | Anticipación del envío y de la cancelación | Interpretación | Implementado |
| ADR-18-21 | Comparación con el período anterior | Interpretación | Implementado |
| ADR-18-22 | Serie de demanda y uso | Interpretación | Implementado |

Las definiciones de cada indicador están en `docs/indicadores-us-18.md` y el diseño de la pantalla, en `docs/diseno-dashboard-us-18.md`.

Desarrollo implementó los ADR 18-02 a 18-22 como propuesta (fases B y C), sin esperar la decisión, así que su revisión es retroactiva: si el equipo decide otra opción, cambia el código. «Implementado» dice que la propuesta está en la pantalla, no que esté aprobada.

---

## ADR-18-02. "No asistió" como métrica propia

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Interpretación |
| Propone | Desarrollo |
| Criterios | US-18 AC3 |
| Casos afectados | `uso/tests/test_indicadores.py`: `test_confirmada_segun_su_check_out`, `test_la_tasa_de_paso_de_cada_etapa` |

**Contexto.** El personal de apoyo registra con `asistio=False` que una persona no llegó a una reserva confirmada, y el sistema le responde "Inasistencia registrada". Pero `Solicitud.objects.inasistencias()` cuenta solo dos casos:

- la aceptada que llegó a su día sin confirmar;
- la cancelada desde el lunes de su semana.

Ese registro no suma en el panel de Sanciones, no acerca a nadie al umbral de `inasistencias_para_sancion` y no aparece en la línea de tiempo de la persona. Confirmar y faltar no se cuenta, y cancelar tarde sí.

**Opciones.**

1. **Agregar `asistio=False` a `inasistencias()`.**
2. **Medirlo en el dashboard como "no asistió"**, sin cambiar `inasistencias()`.

**Propuesta.** Opción 2. La opción 1 cambia lo que ven el solicitante, el validador, el personal de apoyo y el administrador:

- el estado de la solicitud;
- los correos;
- el panel de Sanciones y su umbral;
- y todo `asistio=False` ya registrado empezaría a contar el mismo día.

Esa decisión le corresponde al equipo en otra historia.

*Sentido de "inasistencia" en el dashboard.* En el dashboard, "inasistencia" significa solo `asistio=False`: la persona confirmó y no llegó. El estado de una solicitud con algún ticket así se llama "no asistió". Las otras dos situaciones que `inasistencias()` cuenta conservan su propio nombre: "no confirmada" y "cancelada tarde". Son salidas de la etapa de compromiso del flujo (ADR-18-10). La categoría "inasistencias" que pide AC3 se cubre con "no asistió".

*Tasa de no asistencia.* Solicitudes en "no asistió" sobre las confirmadas terminadas con check-out ("no asistió" + "usada"), con su n. Se cuenta en solicitudes, igual que el resto del flujo (ADR-18-03). La "confirmada sin check-out aún" no entra: no se sabe si la persona llegó. El flujo la muestra como su complemento, la asistencia.

*Diferencia con Sanciones.* El panel de Sanciones usa "inasistencia" en el sentido amplio de `inasistencias()`: no confirmada y cancelada tarde, sin `asistio=False`. Las dos cifras miden cosas distintas y no deben coincidir:

| Situación | Sanciones | Dashboard |
| --- | --- | --- |
| No confirmada | Inasistencia | "No confirmada", salida del compromiso |
| Cancelada tarde | Inasistencia | "Cancelada tarde", salida del compromiso |
| Confirmó y no llegó (`asistio=False`) | No cuenta | "No asistió", salida del uso |

`inasistencias()` y el panel de Sanciones no cambian.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.
- **2026-12-29. Actualización.** El contexto y la tabla de diferencias describen `inasistencias()` antes de `313e7a0` (PR #83), que llegó a `main` por otra rama. Desde ese commit, la función también cuenta la reserva confirmada con ausencia en todos sus bloques (ADR-G-05): es la opción 1. La ausencia ya suma en Sanciones, así que la fila «Confirmó y no llegó» de la tabla no vale para ese caso. Al decidir este ADR hay que revisar esa diferencia.

---

## ADR-18-03. Las horas de ticket como unidad de medida

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Diseño |
| Propone | Desarrollo |
| Criterios | US-18 AC1, AC2, AC4 |
| Casos afectados | `uso/tests/test_vista_indicadores.py`: `test_ocupacion_asignada_confirmada_y_usada`, `test_unidades_por_horas_aprobadas_ignora_el_filtro`; `uso/tests/test_indicadores.py`: `test_la_capacidad_desperdiciada_suma_sus_tres_causas` |

**Contexto.** Los bloques no duran lo mismo, y su duración cambia cuando cambia la jornada. El check-out es por ticket (`SolicitudBloque`), no por solicitud: en una solicitud de varios bloques, la asistencia puede variar de un bloque a otro. El estado de validación y el de confirmación, en cambio, son de la solicitud.

**Opciones.**

1. **Contar solicitudes en todo.**
2. **Contar bloques.**
3. **Medir el volumen en horas de ticket y las proporciones de estados en solicitudes.**

**Propuesta.** Opción 3.

- Ocupación, tabla de Unidades, presión de demanda y capacidad desperdiciada se miden en horas de ticket.
- El flujo de solicitudes y sus tasas de paso (aprobación, confirmación y no asistencia) se cuentan en solicitudes, para que cada etapa cuadre con la anterior (ADR-18-10).

Una solicitud con algún ticket `asistio=False` queda en el estado "no asistió". En horas, cada ticket cuenta por lo suyo: en una solicitud con un ticket usado y otro no asistido, el primero suma a las horas de uso y el segundo a la capacidad desperdiciada (ADR-18-17).

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-04. Grilla de una hora con prorrateo

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Diseño |
| Propone | Desarrollo |
| Criterios | US-18 AC4 |
| Casos afectados | `uso/tests/test_indicadores.py`: `test_prorratear_*`, `test_la_grilla_*`; `uso/tests/test_vista_indicadores.py`: `test_un_bloque_nocturno_alarga_la_grilla_y_la_hora_vacia_queda_sin_oferta`, `test_la_ventana_minima_es_la_de_la_jornada_semanal` y las cuatro pruebas de poca oferta |

**Contexto.** Para comparar la demanda entre franjas hace falta un eje estable. La jornada cambia de forma: un bloque de 08:00 a 09:30 puede pasar a ser de 08:00 a 09:00, y uno de una sola semana puede estar en otra hora. Si las filas de un mapa son bloques, algunas existen solo en ciertas semanas y no se pueden comparar.

**Opciones.**

1. **Filas por bloque.**
2. **Filas por cada franja distinta que se haya observado.**
3. **Una grilla de una hora**, con las horas prorrateadas en cada celda.

**Propuesta.** Opción 3. Cada ticket y cada franja ofrecida aportan a una celda los minutos en que se superponen con ella, divididos por 60. Los cálculos se hacen en Python sobre las filas del período, que son pocas.

- **Ventana.** Las filas cubren `JORNADA_MINIMA`, la misma ventana de la Jornada semanal y de la agenda del validador, y se extienden a toda hora con oferta o demanda en el período. La jornada admite bloques fuera del horario laboral, como uno de 20:00; con una ventana fija no se verían. Un bloque no cruza la medianoche, así que la última fila posible es la de las 23:00. Las columnas siguen la misma regla con lunes a viernes como mínimo.
- **Horas vacías.** Una hora sin oferta dentro de la ventana se muestra con la trama de "sin oferta", no se oculta: ocultarla haría parecer contiguas dos franjas que no lo son. No se recorta la ventana a las horas con oferta, para que dos períodos se lean con las mismas filas.
- **Poca oferta.** Una celda ofrecida en pocas fechas da una presión poco fiable: un bloque nocturno de una sola semana pedido dos veces marca 2,0. Una celda es de poca oferta si se ofreció en menos fechas que el menor entre `N_MINIMO` (5) y las fechas de su día de la semana con alguna oferta en el período. El segundo término evita que un período corto atenúe todo: en una semana cada celda se ofrece a lo más una vez, y en un mes con un lunes feriado las celdas del lunes se comparan con los tres lunes que hubo. La celda se muestra atenuada, con el número de fechas en el tooltip, y no entra en las franjas de mayor y menor demanda.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-05. Sin proyección de la demanda

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Interpretación |
| Propone | Desarrollo |
| Criterios | Requisito (f) del cliente: épocas de mayor demanda a futuro |
| Casos afectados | Ninguno: no hay código |

**Contexto.** Hay una sola sala, con pocos bloques por día y un sistema recién puesto en marcha. Un pronóstico estadístico necesita al menos un año de datos para ver la estacionalidad del calendario académico. Además, la demanda observada está acotada por la capacidad: cuando la sala se llena, deja de crecer aunque la demanda real siga subiendo.

**Opciones.**

1. **Pronosticar ya**, con los datos disponibles.
2. **Mostrar ahora la demanda comprometida y pronosticar cuando haya 12 meses de datos reales.**
3. **No mostrar nada sobre el futuro.**

**Propuesta.** Opción 3. Se propuso primero la opción 2, como historia US-18f, y se descartó (2026-12-29):

- **La demanda comprometida repite lo que ya existe.** El panel de validación muestra la agenda de las próximas semanas con lo pendiente y lo asignado, y el dashboard, con un período a futuro, ya muestra las aprobadas por confirmar, las confirmadas por venir y la ocupación asignada.
- **El pronóstico no se puede construir con confianza.** Necesita un año de datos reales, y aun así, con una sola sala la demanda observada choca con la capacidad: el modelo aprendería el techo de la sala y no la demanda real.
- **Las épocas de mayor demanda (requisito f) se leen en la historia.** La serie mensual de Demanda, con un período de un año, muestra la estacionalidad del calendario académico. El mapa de presión muestra las franjas más disputadas. Hay que informarlo al cliente: el requisito se cubre con lo observado, no con un pronóstico.
- Si con un año de datos reales la serie no basta para planificar, el pronóstico se plantea como una historia nueva.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Propuesta cambiada.** De la opción 2 a la opción 3 (`368b605`).
- **2026-12-29. Implementado.** No hay código que escribir: el dashboard no muestra proyecciones. Falta la decisión del equipo.

---

## ADR-18-06. Rechazo por conflicto según `asignada_a`

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Interpretación |
| Propone | Desarrollo |
| Criterios | US-18 AC3 |
| Casos afectados | `uso/tests/test_indicadores.py`: `test_rechazada_y_rechazada_por_conflicto`, `test_el_tiempo_de_respuesta_va_por_fecha_de_envio_y_sin_los_rechazos_por_conflicto`, `test_un_tramo_malo_se_colorea_solo_si_tiene_casos` |

**Contexto.** Una solicitud se rechaza por tres caminos:

- el validador la rechaza directamente;
- `resolver` la rechaza porque aprobó una rival por el mismo bloque y fecha;
- `liberar` la rechaza cuando el administrador quita el horario.

El segundo camino deja en `asignada_a` la solicitud ganadora. El primero y el tercero guardan lo mismo: quién, cuándo y un motivo en texto.

**Opciones.**

1. **Agregar un campo con la causa del rechazo.**
2. **Distinguir solo el rechazo por conflicto**, que ya se registra.

**Propuesta.** Opción 2. Rechazada por conflicto es una rechazada con `asignada_a` no nulo, y el resto es rechazada, sin distinguir más. El equipo no decidió agregar un campo.

*Tiempo de respuesta.* Mediana de `resuelta_en − creado_en` en las solicitudes resueltas (aceptadas y rechazadas), sin las rechazadas por conflicto, con su n. Se filtra por fecha de creación (ADR-18-12). Va en la sección Validación de solicitudes (US-18d).

- Se usa la mediana porque unas pocas solicitudes olvidadas en la cola arrastrarían un promedio.
- Las rechazadas por conflicto quedan fuera porque heredan el momento en que se aprobó la ganadora: no son una decisión sobre ellas.
- Los rechazos por corte de horario quedan mezclados con las decisiones del validador. La distorsión es menor, porque los cortes son poco frecuentes.

*Descartados en US-18d.* Se probaron y se quitaron tres tarjetas:

- Los rechazos por conflicto, en horas, separados en las que chocaban con la aprobada y las perdidas por arrastre (los demás bloques de una solicitud que se rechaza entera). Las horas que chocaban no son capacidad perdida: el bloque lo usó la aprobada. Eso es demanda no atendida, que ya muestran la tasa de conflicto (Demanda) y la salida "Rechazada por conflicto" del flujo. El arrastre sí es sala libre rechazada, pero responde a una regla (resolver la solicitud entera) y no a un seguimiento por período, y explicarlo pedía un párrafo. Si se discute aprobar por partes, se mide con una consulta puntual.
- La cola de validación (pendientes de ahora, su antigüedad y las vencidas). Mide el momento actual en una pantalla que analiza un período, y el validador ya la ve en su panel, donde puede actuar.
- La capacidad perdida por bloqueos. Los pone el mismo administrador, y la ocupación ya los descuenta de las horas ofrecidas.

*Tramos del tiempo de respuesta.* Menos de 1 día, 1 a 3 días, 3 a 7 días y 7 días o más: los mismos de la anticipación de la cancelación. Si tienen casos, "3 a 7 días" va en naranjo claro y "7 días o más" en naranjo: una respuesta tan tardía deja poco margen para confirmar. Se colorea el tramo malo por definición y no el más grande, que puede ser el deseable (ADR-18-07).

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Propuesta cambiada.** Se quitan de la propuesta las tres tarjetas que se probaron en US-18d (`f537552`).
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-07. Paleta de gráficos del dashboard

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Diseño |
| Propone | Desarrollo |
| Criterios | US-18 AC1 a AC4 |
| Casos afectados | `uso/tests/test_indicadores.py`: `test_cada_estado_pertenece_a_una_etapa_y_solo_las_salidas_llevan_color` |

**Contexto.** `docs/estilo.md` reparte los colores del manual de marca entre la marca, el texto, la acción y los avisos, pero no prevé gráficos. Faltan:

- una escala para el mapa de presión;
- colores para las salidas del flujo;
- un color para "sin oferta";
- un color para lo que es un problema.

La regla del proyecto es no escribir colores literales fuera de `marca.css`, y el dashboard no debe modificar el resto del sistema.

**Opciones.**

1. **Agregar los tokens de gráficos a `marca.css`.**
2. **Derivarlos en la hoja de estilos del dashboard a partir de las variables de `marca.css`**, con `var()` y `color-mix()`.

**Propuesta.** Opción 2, con una excepción.

- **Tokens.** Los colores del dashboard viven en `uso/static/uso/indicadores.css` y se derivan de `marca.css`. La excepción es `--azul-profundo` (`#006699`), un color del manual que no tenía token: se agregó a `marca.css`, en una sección "Solo gráficos", porque no hay forma de derivarlo de los demás.
- **Flujo.** Lo que avanza va en tinta y lo que sigue en curso, en gris. Las salidas usan solo colores del manual, asignados por quién causó la salida: la validación (turquesa para el conflicto, ciruela para la vencida sin resolver), quien liberó la sala a tiempo (azul profundo, azul claro para la administración) y quien la desperdició (naranjo, naranjo claro para la no confirmada). La rechazada va en naranjo.
- **Presión.** Divergente alrededor de 1: turquesa bajo 1 (sobra sala), gris en el medio y naranjo sobre 1 (se disputa).
- **Niveles de alerta.** El color cálido marca solo lo que es un problema por definición, nunca la barra más grande: naranjo claro (`--precaucion`) para el nivel medio y naranjo (`--marca`) para el alto. Se usan en los tramos tardíos del tiempo de respuesta (ADR-18-06), en "Menos de 1 día" de la anticipación de la cancelación (ADR-18-20) y en los meses de incidentes (ADR-18-18). Un tramo con nivel y sin casos queda en tinta.
- Cada fila del flujo se validó con el script de la paleta, con visión normal y daltonismo. Los pares que quedan bajo el mínimo se aceptan porque los separa un hueco y cada uno lleva su nombre. El detalle está en `docs/diseno-dashboard-us-18.md`.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-08. Qué cuenta como ocupación

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Interpretación |
| Propone | Desarrollo |
| Criterios | US-18 AC1 |
| Casos afectados | `uso/tests/test_vista_indicadores.py`: `test_ocupacion_asignada_confirmada_y_usada`, `test_con_area_el_numerador_es_del_area_y_la_oferta_es_toda` |

**Contexto.** AC1 pide la tasa de ocupación de la sala, pero no dice qué cuenta como ocupado. El flujo tiene tres momentos distintos:

- una reserva aceptada asigna la sala;
- una confirmada compromete su uso;
- un check-out con `asistio=True` es el uso real.

Entre uno y otro se pierden horas por no confirmadas, cancelaciones e inasistencias. El denominador también hay que definirlo.

**Opciones.**

1. **Horas aceptadas sin cancelar sobre horas ofrecidas.**
2. **Horas usadas sobre horas ofrecidas.**
3. **Las tres tasas (asignada, confirmada y usada) sobre las mismas horas ofrecidas**, con la usada como principal.

**Propuesta.** Opción 3. Las horas ofrecidas son las de los bloques vigentes en cada fecha menos los bloqueos efectivos (ADR-G-34). La ocupación es el flujo de solicitudes medido en horas y va junto a él en el Resumen (ADR-18-14).

La diferencia entre la tasa asignada y la usada no es la capacidad desperdiciada: incluye también lo que sigue en curso (por venir, confirmada sin check-out aún). La capacidad desperdiciada se define aparte (ADR-18-17).

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-09. Las unidades se miden en horas

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Interpretación |
| Propone | Desarrollo |
| Criterios | US-18 AC2 |
| Casos afectados | `uso/tests/test_indicadores.py`: `test_la_tasa_de_paso_de_cada_etapa`, `test_la_vencida_sale_del_flujo_y_cuenta_en_la_aprobacion`; `uso/tests/test_vista_indicadores.py`: `test_unidades_por_horas_aprobadas_ignora_el_filtro` |

**Contexto.** AC2 pide el ranking según la cantidad de bloques solicitados y aprobados. Los bloques no duran lo mismo, así que contarlos iguala uno de 90 minutos con uno de 60. El requisito original del cliente hablaba de horas. Además, AC2 no considera el uso: una unidad puede encabezar las aprobaciones y no usar la sala.

**Opciones.**

1. **Contar bloques**, como dice el AC.
2. **Medir en horas.**
3. **Medir en horas y mostrar también la cantidad de bloques.**

**Propuesta.** Opción 2, según ADR-18-03. Cada unidad muestra horas solicitadas, aprobadas y de uso. Las horas de uso se agregan como contexto y no reemplazan lo que pide el AC. El ranking es la tabla de Unidades (ADR-18-19), ordenada por defecto por horas aprobadas.

*Tasa de aprobación.* Aceptadas sobre resueltas y vencidas, en solicitudes, con su n. Resueltas son las aceptadas y las rechazadas, incluidas las rechazadas por conflicto. Vencidas son las pendientes que llegaron a su fecha sin resolverse: ya no se pueden aprobar, así que cuentan como no aprobadas. Las pendientes que todavía pueden resolverse no tienen resultado y las retiradas no llegaron a decidirse, así que quedan fuera. Se muestra como tasa de paso de la primera etapa del flujo (ADR-18-10). La tabla de Unidades no la repite (ADR-18-19).

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-10. Flujo de solicitudes por etapas

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Interpretación |
| Propone | Desarrollo |
| Criterios | US-18 AC3 |
| Casos afectados | `uso/tests/test_indicadores.py`: `estado` (`test_pendiente_y_retirada` a `test_confirmada_que_no_termina_esta_por_venir`), `test_cada_etapa_cuadra_y_lo_que_avanza_entra_a_la_siguiente`, `test_lo_que_sigue_en_curso_no_es_una_salida`, `test_la_vencida_sale_del_flujo_y_cuenta_en_la_aprobacion`; `uso/tests/test_vista_indicadores.py`: `test_flujo_del_escenario`, `test_las_aprobadas_del_flujo_son_las_aceptadas_de_unidades` |

**Contexto.** AC3 pide la distribución en aprobadas, rechazadas, canceladas e inasistencias. Esa división tiene tres problemas:

- **Las categorías se superponen.** Según `inasistencias()`, una cancelación desde el lunes de la semana de la reserva es a la vez cancelada e inasistencia, así que la distribución no suma el total.
- **"Inasistencia" tiene dos sentidos en el sistema:** el de las sanciones (no confirmada o cancelada tarde) y el del check-out (`asistio=False`, ADR-18-02).
- **Faltan estados:** las pendientes, las retiradas, las reservas que todavía no llegan a su fecha y las canceladas por la administración al quitar horario.

La primera versión de este ADR agrupaba los estados excluyentes en las cinco categorías del AC, en una barra. La barra mezclaba momentos distintos: una "aprobada" por venir y una usada quedaban en el mismo grupo, y no se veía en qué paso se pierde la sala.

**Opciones.**

1. **Las cuatro categorías del AC**, aunque se superpongan.
2. **Estados excluyentes**, agrupados en las categorías del AC.
3. **Estados excluyentes**, ordenados como un flujo por etapas: creadas → aceptadas → confirmadas → usadas.

**Propuesta.** Opción 3. Cada solicitud cae en un solo estado excluyente (`docs/indicadores-us-18.md`), y cada estado pertenece a una sola etapa. Cada etapa muestra lo que entra, lo que avanza a la siguiente, lo que sale con el nombre de su estado y lo que sigue en curso. Se cuenta en solicitudes (ADR-18-03).

| Etapa | Entran | Avanzan | Salen | Siguen en curso |
| --- | --- | --- | --- | --- |
| Solicitud | Creadas: todas las del período | Aceptadas | Rechazada, rechazada por conflicto, retirada, vencida sin resolver | Pendiente |
| Compromiso | Aceptadas | Confirmadas | No confirmada, cancelada a tiempo, cancelada tarde, cancelada por la administración | Por confirmar |
| Uso | Confirmadas | Usadas | No asistió | Por venir, confirmada sin check-out aún |

- **Cuadre.** En cada etapa, entran = avanzan + salen + siguen en curso, y lo que avanza es lo que entra a la etapa siguiente.
- **Lo que sigue en curso no es una salida.** La confirmada sin check-out aún todavía puede recibir su check-out; mientras no lo tenga, no se sabe si se usó.
- **Las cancelaciones salen todas en el compromiso.** Al cancelar, la confirmación se sobrescribe, así que no se sabe si una cancelada había confirmado antes. Por eso ninguna cancelación aparece en la etapa de uso.
- **Tasa de paso.** Cada etapa muestra su tasa con su n, que es el indicador de esa etapa: la tasa de aprobación (ADR-18-09), la de confirmación (ADR-18-16) y la de uso, que es 1 menos la tasa de no asistencia (ADR-18-02). Algunas salidas no entran en el denominador de su tasa: las retiradas, las canceladas por la administración y las canceladas cuyo plazo de confirmación no venció.

*Las categorías de AC3.* | AC3 | En el flujo |
| --- | --- |
| Aprobadas | Lo que avanza de la etapa Solicitud |
| Rechazadas | Rechazada y rechazada por conflicto, salidas de la etapa Solicitud |
| Canceladas | Cancelada a tiempo, cancelada tarde y cancelada por la administración, salidas del compromiso |
| Inasistencias | No asistió, salida del uso |

Las demás salidas no caben en las categorías de AC3 y se muestran con su nombre: la retirada y la vencida sin resolver, en la etapa Solicitud, y la no confirmada, en el compromiso.

*Sentido de "inasistencia".* En el dashboard, "inasistencia" significa solo `asistio=False` (ADR-18-02). La no confirmada y la cancelada tarde aparecen como salidas del compromiso, con su propio nombre, y no como inasistencias. El panel de Sanciones sí las cuenta como inasistencias, así que sus cifras no coinciden con las del dashboard y no deben compararse.

*Consecuencias.* - El estado "por venir" se divide en "por confirmar" (aceptada sin confirmar, antes de su fecha) y "por venir" (confirmada con algún ticket sin terminar).
- La barra de estados se reemplaza por la tarjeta del flujo, y el detalle de los estados pasa a la tabla de la tarjeta.
- La tarjeta dibuja el flujo como una cascada: una fila por etapa, todas a la escala de las creadas, en vez de un paso por hito. El último hito, usadas, no es una etapa y no tiene salidas, así que va como lo que avanza en la fila del uso. No se usa un Sankey: el flujo no se ramifica, y lo que sigue en curso se vería como una salida (`docs/diseno-dashboard-us-18.md`).

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-28. Propuesta cambiada.** De la opción 2, los estados agrupados en las categorías del AC en una barra, a la opción 3 (`16e41ae`).
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-11. La demanda se mide por franja horaria en relación con la oferta

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Interpretación |
| Propone | Desarrollo |
| Criterios | US-18 AC4 |
| Casos afectados | `uso/tests/test_vista_indicadores.py`: `test_presion_dos_pedidas_sobre_una_ofrecida`, `test_una_celda_sin_oferta_no_tiene_presion`, `test_clases_de_presion` |

**Contexto.** AC4 pide los bloques horarios de mayor y menor demanda. Los bloques cambian en el tiempo: un cambio de horario crea un bloque nuevo, y un bloque de una sola semana puede tener otra franja. Si se ranquean bloques, uno que existió pocas semanas aparece como poco demandado aunque se haya pedido cada vez que se ofreció.

**Opciones.**

1. **Ranquear los bloques por cantidad de solicitudes.**
2. **La grilla de ADR-18-04**, con las horas solicitadas por celda.
3. **La misma grilla**, dividida por las horas ofrecidas en cada celda.

**Propuesta.** Opción 3, en un mapa de calor.

- Cada celda muestra la presión de demanda: horas solicitadas sobre horas ofrecidas. Puede superar 1 cuando varios solicitantes compiten por la misma franja.
- Las celdas sin oferta se muestran como tales, no como demanda cero.
- Las tres franjas con oferta de mayor y de menor presión se destacan dentro del mapa.

*Sin mapa de horas aprobadas (US-18d).* Se descartó un segundo mapa con las horas aprobadas sobre las ofrecidas. Cada bloque y fecha admite una sola aprobada, así que ese mapa repite el de presión recortado en 100 %: donde la presión es baja, casi todo lo pedido se aprueba, y donde es alta, la franja sale llena. Lo único propio serían los rechazos del validador por franja, y eso ya lo dice la tasa de aprobación del flujo.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Propuesta cambiada.** Se descarta el segundo mapa, el de horas aprobadas (`f537552`).
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-12. Alcance de los filtros por fecha y por área

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Interpretación |
| Propone | Desarrollo |
| Criterios | US-18 AC5 |
| Casos afectados | `uso/tests/test_vista_indicadores.py`: `test_con_area_el_numerador_es_del_area_y_la_oferta_es_toda`, `test_unidades_por_horas_aprobadas_ignora_el_filtro`; `uso/tests/test_indicadores.py`: `test_la_tasa_de_conflicto_cuenta_pares_bloque_fecha`, `test_el_tiempo_de_respuesta_va_por_fecha_de_envio_y_sin_los_rechazos_por_conflicto` |

**Contexto.** AC5 pide que todos los indicadores se filtren por rango de fechas y por área académica.

- **Fechas:** una solicitud tiene varias fechas (creación, reserva, resolución, cancelación), y el AC no dice cuál filtra.
- **Área:** no todos los indicadores admiten el filtro.
  - El ranking de unidades, filtrado por una unidad, queda con un solo elemento.
  - La sala es compartida por todas las áreas.
  - Las áreas de un bloque se editan sin historia, así que la oferta de una área no se puede reconstruir hacia atrás.

**Opciones.**

1. **Aplicar los dos filtros a todo.**
2. **Fijar qué fecha filtra cada indicador y aplicar el filtro de área solo donde se puede atribuir.**

**Propuesta.** Opción 2.

- **Fecha:** los indicadores se filtran por fecha de reserva, salvo el tiempo de respuesta del validador, que se filtra por fecha de creación.
- **Área:** se filtra todo lo que se atribuye por `solicitud.area`.
  - La ocupación filtrada es la parte de toda la oferta que usó esa área.
  - La presión de demanda filtrada divide las horas que pidió el área por toda la oferta.
  - La tasa de conflicto filtrada cuenta los conflictos en que participó el área.
  - La tabla de Unidades no se filtra por área: con una unidad elegida, su fila se destaca entre las demás.

`docs/indicadores-us-18.md` indica la fecha y el filtro de área de cada indicador.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-13. Período y fecha de actualización en la cabecera

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Interpretación |
| Propone | Desarrollo |
| Criterios | US-18 AC6 |
| Casos afectados | `uso/tests/test_vista_indicadores.py`: `test_la_cabecera_dice_periodo_y_ultimo_check_out` |

**Contexto.** AC6 pide que cada gráfico indique su período y la fecha de actualización de los datos. Hay dos dificultades:

- Todos los gráficos comparten el filtro de fechas, así que el período sería el mismo texto repetido en cada uno.
- Los indicadores se calculan al consultar, de modo que la "fecha de actualización" sería siempre la hora de la consulta y no diría nada sobre los datos. Lo que sí puede estar atrasado es el uso real, que depende de que el personal de apoyo registre el check-out.

**Opciones.**

1. **Repetir en cada gráfico el período y la hora de consulta.**
2. **Mostrarlos una vez en la cabecera**, y en un gráfico solo cuando su período sea distinto.

**Propuesta.** Opción 2.

- La cabecera indica el período, la hora del cálculo, el último check-out registrado y la cobertura del check-out: tickets confirmados y terminados con check-out, sobre todos los tickets confirmados y terminados.
- Un dato con otro período lo indica donde aparece: la comparación con el período anterior dice "a la fecha" o "vs. anterior", y su recuadro nombra los dos tramos comparados (ADR-18-21). En la serie, una semana o un mes que el período corta va marcado como incompleto (ADR-18-22).
- Si más adelante se guarda el cálculo en caché, la fecha de actualización pasa a ser la del cálculo guardado.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-14. Secciones por etapa del flujo

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Diseño |
| Propone | Desarrollo |
| Criterios | US-18 AC1 a AC4 |
| Casos afectados | `uso/tests/test_vista_indicadores.py`: `test_las_secciones_sin_indicadores_no_se_muestran`, `test_una_seccion_sin_indicadores_no_se_muestra`, `test_sin_datos_la_pantalla_lo_dice` |

**Contexto.** La pantalla de US-18 núcleo pone uno tras otro ocupación, ranking, estados y presión de demanda. Las historias derivadas suman más de quince indicadores. Sin un orden común, cada uno queda donde se agregó y la pantalla no dice en qué paso del flujo se pierde la sala.

**Opciones.**

1. **Una sección por historia (18b, 18c, …).**
2. **Una sección por criterio de aceptación.**
3. **Una sección por etapa del flujo**, con un resumen al comienzo.

**Propuesta.** Opción 3. Las secciones, en este orden:

| Sección | Contenido |
| --- | --- |
| Resumen | El flujo de solicitudes (ADR-18-10), con las tasas de aprobación, confirmación y asistencia, y la ocupación (ADR-18-08), que es el mismo flujo medido en horas. Ambos con la comparación con el período anterior (ADR-18-21) |
| Demanda | Lo que se pide: serie de demanda y uso (ADR-18-22), presión de demanda, tasa de conflicto, anticipación del envío |
| Validación de solicitudes | Lo que decide el validador: tiempo de respuesta. La aprobación es la tasa de paso del flujo |
| Compromiso y uso | Lo que pasa con lo aprobado: capacidad desperdiciada, anticipación de la cancelación, incidentes. La confirmación y la asistencia son tasas de paso del flujo |
| Unidades | La tabla de Unidades (ADR-18-19) |

- Un indicador va en la sección de la etapa que mide y se muestra una sola vez. Las tasas de paso están en el flujo y ninguna sección las repite.
- **Una sección sin indicadores no se muestra.** Se refiere a las secciones cuyos indicadores todavía no existen. Un indicador sin datos en el período sí se muestra, con su estado vacío.
- Cada sección lleva un título. No lleva texto de introducción.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-15. Tasa de conflicto por pares bloque-fecha

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Interpretación |
| Propone | Desarrollo |
| Criterios | Requisito del cliente: disputa por la sala (US-18c) |
| Casos afectados | `uso/tests/test_indicadores.py`: `test_la_tasa_de_conflicto_cuenta_pares_bloque_fecha` |

**Contexto.** Dos o más solicitudes pueden pedir el mismo bloque en la misma fecha. El validador aprueba una y `resolver` rechaza las otras por conflicto (ADR-18-06). Medir el conflicto con las rechazadas por conflicto deja fuera los choques que todavía están pendientes y los que se resolvieron al cancelar o rechazar por otro motivo.

**Opciones.**

1. **Rechazadas por conflicto sobre resueltas.**
2. **Solicitudes que comparten algún bloque-fecha con otra**, sobre las solicitudes.
3. **Pares bloque-fecha pedidos por dos o más solicitudes**, sobre los pares bloque-fecha pedidos.

**Propuesta.** Opción 3, en la sección Demanda, con su n (los pares pedidos).

- Un par bloque-fecha es pedido si al menos una solicitud no retirada tiene un ticket con ese bloque y esa fecha, en cualquier otro estado.
- Las retiradas quedan fuera: se retiran antes de cualquier decisión y a menudo se reemplazan por otra solicitud de la misma persona.
- Se cuentan pares, no solicitudes: una solicitud de tres bloques que choca en uno aporta un solo par en conflicto.
- Filtrada por área, cuenta los pares que pidió el área y, de ellos, los que también pidió otra solicitud, de cualquier área (ADR-18-12).

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-16. Tasa de confirmación con el plazo vencido

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Interpretación |
| Propone | Desarrollo |
| Criterios | Requisito del cliente: compromiso con la reserva (US-18b) |
| Casos afectados | `uso/tests/test_indicadores.py`: `test_la_tasa_de_paso_de_cada_etapa` |

**Contexto.** Una aceptada se puede confirmar hasta el día anterior a su fecha (`confirmar_hasta`). Antes de eso, no confirmar todavía no es un resultado. Al cancelar, la confirmación se sobrescribe, así que una cancelada no dice si había confirmado. Las canceladas por la administración (`liberar`) no dependen del solicitante.

**Opciones.**

1. **Confirmadas sobre todas las aceptadas del período.**
2. **Confirmadas sobre confirmadas y no confirmadas**, sin las canceladas.
3. **Confirmadas sobre las aprobadas con el plazo vencido**, sin las canceladas por la administración, contando cualquier otra cancelada como no confirmada.

**Propuesta.** Opción 3, en solicitudes y con su n.

- **Denominador.** Aceptadas con `fecha ≤ hoy`, sin las canceladas por la administración.
- **Numerador.** Las de ese grupo con confirmación `CONFIRMADA`, cualquiera sea su uso después.
- Las canceladas a tiempo y las tarde cuentan como "no confirmó". La opción 2 premiaría cancelar en vez de confirmar.
- Es la tasa de paso de la etapa de compromiso (ADR-18-10).

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-17. Capacidad desperdiciada

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Interpretación |
| Propone | Desarrollo |
| Criterios | Requisito del cliente: horas aprobadas que no se usaron (US-18b) |
| Casos afectados | `uso/tests/test_indicadores.py`: `test_la_capacidad_desperdiciada_suma_sus_tres_causas` |

**Contexto.** Una hora aprobada puede no usarse por varias causas. Unas liberan la sala con tiempo para que otro la pida y otras no. La versión anterior (ADR-18-08) la definía como la diferencia entre la ocupación asignada y la usada, que incluye lo que todavía sigue en curso.

**Opciones.**

1. **Horas aprobadas menos horas usadas.**
2. **Las horas aprobadas que no se usaron ni se liberaron a tiempo**, por causa.

**Propuesta.** Opción 2, en horas de ticket (ADR-18-03):

- horas de las no confirmadas;
- horas de las canceladas tarde;
- horas de los tickets con `asistio=False`.

Se muestra el total, el desglose por causa y su proporción sobre las horas aprobadas del período sin las canceladas por la administración.

- Las horas de "confirmada sin check-out aún" no se cuentan: no se sabe si se usaron, así que la proporción es un piso. No van en la lista de causas, donde se leían como una cuarta causa y su cifra era la más grande: se nombran en el recuadro de la proporción. La señal principal de esa incertidumbre es la cobertura del check-out de la cabecera (AC6).
- Las canceladas a tiempo no cuentan: liberaron la sala antes de su semana.
- Las canceladas por la administración no cuentan: la sala se retiró, no se desperdició.
- Lo que sigue en curso (por confirmar, por venir) no cuenta.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-18. Usos con incidente

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Interpretación |
| Propone | Desarrollo |
| Criterios | Requisito del cliente: estado de la sala después de cada uso (US-18e) |
| Casos afectados | `uso/tests/test_indicadores.py`: `test_los_incidentes_se_cuentan_por_uso`, `test_los_incidentes_van_por_mes_con_el_mes_en_curso_incompleto`, `test_sin_usos_no_hay_incidentes`, `test_los_meses_de_incidentes_se_colorean_por_umbral_y_con_base_suficiente` |

**Contexto.** Un incidente es cada pregunta del check-out respondida "No", una fila de `uso.services.incidentes()`. Un check-out con `asistio=False` no guarda respuestas, así que todo incidente sale de un uso. Un solo uso puede tener varios incidentes, de modo que contar incidentes y contar usos con incidentes dicen cosas distintas.

**Opciones.**

1. **Total de incidentes.**
2. **Incidentes por cada 100 usos.**
3. **Incidentes por cada 100 usos y porcentaje de usos con al menos un incidente**, con desglose por sección y por pregunta.
4. **Porcentaje de usos con al menos un incidente**, con su base.

**Propuesta.** Opción 4, en el período y por mes. Se propuso primero la opción 3 y se redujo al implementarla (US-18e):

- **Usos con incidente:** usos con al menos un incidente / usos, con los usos escritos al lado. Un porcentaje con su base se lee de inmediato; una tasa por cada 100 usos obliga a explicar que un uso puede tener varios.
- Si el equipo cambia qué es un incidente, cambia `incidentes()` y este indicador lo sigue.

*Implementación (US-18e).* Una tarjeta, Incidentes, a todo el ancho al final de Compromiso y uso:

- La cifra es el porcentaje de usos con algún incidente, y debajo, de cuántos usos se habla. La cantidad de incidentes queda en el recuadro y al lado de cada mes.
- Con más de un mes en el período, una barra por mes con el mismo porcentaje, con el mes en curso o cortado más tenue. Cada fila tiene sus cifras en columnas alineadas: el porcentaje y los usos en que se basa antes de la barra, y los incidentes después. No hay "Ver tabla": la tarjeta tiene espacio para escribirlas.
- **Niveles de alerta.** La barra de un mes va en naranjo claro (`--precaucion`) desde 15 % de usos con incidente y en naranjo (`--marca`) desde 25 %; bajo 15 %, en tinta. Un mes con menos de 5 usos no se colorea. Los umbrales son una propuesta para validar con el cliente (`NIVELES_INCIDENTES`).
- **Sin desglose por sección ni por pregunta.** Se probó y se descartó para no sumar complejidad. Además, el administrador puede editar el listado: una corrección de texto partía una pregunta en dos filas, y una pregunta agregada a mitad del período acumulaba menos incidentes sin fallar menos. Las preguntas de cada incidente se ven en el historial de incidencias del check-out.
- El porcentaje depende del listado: con más preguntas hay más ocasiones de responder "No". Al comparar meses, un cambio en el listado puede mover la cifra sin que la sala haya cambiado.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Propuesta cambiada.** De la opción 3 a la opción 4, al implementarla (`172275b`).
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-19. Una sola tabla de Unidades

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Diseño |
| Propone | Desarrollo |
| Criterios | US-18 AC2 |
| Casos afectados | `uso/tests/test_vista_indicadores.py`: `test_unidades_se_ordenan_por_cualquier_columna`, `test_un_orden_desconocido_cae_al_de_por_defecto`, `test_los_enlaces_de_orden_conservan_los_filtros`; `uso/tests/test_indicadores.py`: `test_unidades_cuenta_las_solicitudes_emitidas` |

**Contexto.** AC2 pide un ranking de unidades. Las historias derivadas proponían datos por unidad en cada etapa: confirmación, no asistencia, solicitudes emitidas. Con un ranking por indicador, la misma unidad aparece en varias listas, ordenada de distinta forma en cada una.

**Opciones.**

1. **Un ranking por indicador.**
2. **Una sola tabla**, una fila por unidad, con una columna por etapa y ordenable por cualquier columna.

**Propuesta.** Opción 2, en la sección Unidades.

| Etapa | Columnas en US-18 núcleo | Columnas que agregan las historias |
| --- | --- | --- |
| Solicitud | Horas solicitadas | Solicitudes emitidas (US-18c) |
| Validación de solicitudes | Horas aprobadas | — |
| Compromiso y uso | Horas de uso | — |

- Se mide en horas; en la etapa de uso, en horas de uso. Cada columna lleva la unidad en su nombre ("Horas solicitadas", "Horas aprobadas", "Horas de uso"), así que no hace falta una fila de grupos.
- **Sin tasas.** La tabla tuvo primero una tasa de aprobación en solicitudes, que se confundía con la del flujo, y después "% h aprobadas", "% h confirmadas" y "% h no asistidas", en horas. Las tres se quitaron (decidido por el usuario el 2026-12-29): eran demasiadas columnas, y cada una tenía un denominador distinto que no se deduce de las columnas de horas. Lo que dicen ya se ve en la barra de cada unidad, que dibuja las horas solicitadas, aprobadas y de uso a la misma escala, y las tasas del período están en el flujo. La no asistencia por persona está en Sanciones.
- **Orden.** Por defecto, por horas aprobadas, de mayor a menor. Cada encabezado es un enlace con `?orden=` (con `-` para el orden descendente) que conserva los filtros, sin JavaScript. Un orden que ya no existe, como el de una tasa quitada, vuelve al de por defecto.
- **Celular.** Una tarjeta por unidad, con las cuatro cifras en una fila.
- No se filtra por área (ADR-18-12).

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Propuesta cambiada.** Se quitan las tasas de la tabla de Unidades (`6914bac`).
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-20. Anticipación del envío y de la cancelación

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Interpretación |
| Propone | Desarrollo |
| Criterios | Requisito del cliente: con cuánto tiempo se pide y se cancela (US-18b, US-18c) |
| Casos afectados | `uso/tests/test_indicadores.py`: `test_la_anticipacion_del_envio_cuenta_dias_de_chile`, `test_la_anticipacion_de_la_cancelacion_no_cuenta_a_la_administracion`, `test_un_tramo_malo_se_colorea_solo_si_tiene_casos` |

**Contexto.** La anticipación dice con cuánto tiempo se planifica el uso de la sala. Las dos anticipaciones tienen datos distintos: el envío tiene fecha en toda solicitud, mientras que la cancelación solo en las que canceló el solicitante.

**Opciones.**

1. **Promedio.**
2. **Mediana.**
3. **Distribución.**

**Propuesta.** Opción 3 para el envío y opción 2 para la cancelación.

- **Anticipación del envío** (Demanda, US-18c): distribución de `fecha − creado_en`, con `creado_en` en fecha local de Chile, en días, con la mediana y su n, en seis tramos (0 a 1, 2 a 3, 4 a 7, 8 a 14, 15 a 30 y más de 30 días). Una solicitud creada después de su fecha no puede ocurrir y queda fuera. Se usa la opción 3 porque la ventana de reserva acota los valores y la forma dice si se pide a última hora o al abrir la ventana.
- **Anticipación de la cancelación** (Compromiso y uso, US-18b): mediana del inicio del primer bloque menos `cancelada_en`, con su n; en horas, o en días desde las 48 h. Se usa la opción 2 porque hay pocas cancelaciones para una distribución fina. Debajo van cuatro tramos con su cantidad (menos de 1 día, 1 a 3, 3 a 7 y 7 días o más), que dicen si se cancela a última hora sin dibujar un histograma. Las canceladas por la administración no tienen `cancelada_en` y quedan fuera.
- Ninguna usa promedio: unas pocas solicitudes hechas con meses de anticipación lo moverían.
- En la anticipación de la cancelación, el tramo "Menos de 1 día" va en naranjo si tiene casos: es la cancelación que no deja la sala a otro (ADR-18-07).

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-21. Comparación con el período anterior

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Interpretación |
| Propone | Desarrollo |
| Criterios | Requisito del cliente: evolución del uso (US-18b); US-18 AC6 |
| Casos afectados | `uso/tests/test_indicadores.py`: `test_el_periodo_anterior_tiene_la_misma_duracion`, `test_un_periodo_que_no_empieza_no_se_compara`, `test_sin_casos_suficientes_no_hay_diferencia`, `test_el_signo_de_una_diferencia` |

**Contexto.** Una cifra sola no dice si la sala se usa más o menos que antes. El período lo elige el administrador, a veces en curso, y un mes incompleto comparado con uno entero siempre parece una caída.

**Opciones.**

1. **Sin comparación.**
2. **Contra el período anterior de igual duración.**
3. **Contra el mismo período del año anterior.**

**Propuesta.** Opción 2, en el Resumen.

- Se comparan las creadas, las tres tasas de paso del flujo y la ocupación usada. Las tasas, en puntos porcentuales; las creadas, en diferencia absoluta y relativa.
- Si el período son meses enteros, el anterior son los mismos meses de antes (diciembre contra noviembre, un trimestre contra el anterior). Si no, el mismo largo justo antes.
- **Período en curso.** Los dos se cortan en los días ya transcurridos y la diferencia dice "a la fecha". Un período que todavía no empieza no se compara.
- No se muestra la diferencia si alguno de los dos tiene menos de 5 casos.
- Va en gris: subir o bajar no es bueno ni malo por sí solo. El recuadro dice el valor anterior y los tramos comparados.
- La opción 3 necesita un año de datos reales; queda para cuando los haya.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.

---

## ADR-18-22. Serie de demanda y uso

| Campo | Valor |
| --- | --- |
| Estado | Implementado |
| Tipo | Interpretación |
| Propone | Desarrollo |
| Criterios | Requisito del cliente: épocas de mayor demanda (US-18c); ADR-18-05 |
| Casos afectados | `uso/tests/test_indicadores.py`: `test_la_serie_va_por_semana_y_marca_los_tramos_incompletos`, `test_la_serie_va_por_mes_en_periodos_largos` |

**Contexto.** Las épocas de mayor demanda se ven en el tiempo, no en un total. Sin pronóstico (ADR-18-05), la serie es lo que responde el requisito (f).

**Opciones.**

1. **Una serie por fecha de creación.**
2. **Una serie por fecha de reserva**, por semana o por mes según el largo del período.
3. **La serie de la opción 2 con los hitos del calendario académico anotados.**

**Propuesta.** Opción 2, en la sección Demanda.

- Horas solicitadas y horas de uso de cada tramo, por fecha de reserva, como el resto del dashboard (ADR-18-12). El uso va dentro de lo solicitado.
- Por semana, de lunes a domingo, si el período dura menos de 92 días; si no, por mes.
- Una semana o un mes que el período corta, o que todavía no termina, va más tenue y con borde punteado: su uso todavía puede crecer.
- Las cifras de cada tramo están en "Ver tabla".
- Se descarta la opción 3: el calendario académico no está en el sistema y cambia cada año; mantenerlo sería una tarea nueva para el administrador.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-29. Implementado.** La propuesta de desarrollo está en la pantalla. Falta la decisión del equipo.
