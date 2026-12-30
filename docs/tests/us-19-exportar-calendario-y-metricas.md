# Documentación de Pruebas: US-19: Exportar calendario y métricas

## Historia de Usuario
> **Como** administrador,
<br>
> **Quiero** exportar el calendario y las métricas a CSV, Excel o PDF,
<br>
> **Para** incluirlas en informes institucionales.

---

**Ruta Implementación:** `src/uso/tests/test_exportar_calendario_y_metricas.py`

## Criterios de Aceptación
- **AC1: Exportación del calendario y de los indicadores:** El administrador debe poder exportar el calendario de un periodo seleccionado y los indicadores del dashboard.
  - **[001]:** Calendario de una semana con reservas de uno y de dos bloques (confirmar el flujo principal en que el administrador descarga el calendario del periodo con cada bloque reservado)
  - **[002]:** Reservas en los extremos del periodo seleccionado (verificar que el archivo incluye el primer y el último día del periodo y excluye el anterior y el siguiente)
  - **[003]:** Semana con solicitudes rechazadas, retiradas, canceladas y no confirmadas (impedir que el informe presente como reservado un horario que quedó libre)
  - **[004]:** Semana con un bloqueo que empezó antes (asegurar que el archivo distingue los días en que la sala no se ofreció de un día sin reservas, aunque el bloqueo venga de la semana anterior)
  - **[005]:** Los cuatro indicadores del dashboard en un periodo (confirmar que el administrador descarga todos los indicadores con los mismos valores que ve en la página)
  - **[006]:** Campos para elegir el periodo del calendario a exportar (comprobar que el calendario ofrece el inicio y el término del periodo, cada uno con su etiqueta vinculada)
  - **[007]:** Exportación sin sesión o con una cuenta de otro rol (impedir que un visitante, un solicitante, un validador o el personal de apoyo descarguen el archivo con su dirección directa)
  - **[008]:** Semana con un solo bloque bloqueado (garantizar que el archivo no da por bloqueado el día completo cuando la agenda bloquea un solo bloque)
  - **[009]:** Bloque bloqueado que después se quitó de la jornada (impedir que el calendario de un periodo pasado se arme con la jornada de hoy y pierda lo que estaba bloqueado)
- **AC2: Formatos de la exportación:** La exportación debe estar disponible al menos en CSV y Excel para datos, y en PDF para informe.
  - **[001]:** Formatos ofrecidos en el calendario y en los indicadores (confirmar el flujo principal en que el administrador encuentra CSV, Excel y PDF en las dos páginas que se exportan)
  - **[002]:** CSV con un área que tiene comas y tildes en su nombre (garantizar que el archivo es un CSV que se abre con sus columnas y sus letras intactas)
  - **[003]:** Excel con los indicadores en celdas numéricas (asegurar que el archivo es un libro de Excel con datos que se pueden sumar, y no un CSV con otra extensión)
  - **[004]:** PDF con los indicadores de un área con tildes en su nombre (verificar que el informe es un PDF con texto legible y no una página web con otra extensión)
  - **[005]:** Área y motivo que empiezan como una fórmula (prevenir que Excel ejecute, al abrir el archivo, un texto que escribió otra persona)
  - **[006]:** Formato manipulado en la petición (prevenir un error del servidor ante un formato que la página no ofrece)
  - **[007]:** Formato manipulado al exportar los indicadores (prevenir el mismo error en la otra dirección de la exportación)
- **AC3: Filtros aplicados en pantalla:** La exportación debe respetar los filtros aplicados en pantalla al momento de exportar.
  - **[001]:** Indicadores exportados con un rango de fechas y un área elegidos (confirmar el flujo principal en que el archivo cuenta solo lo que la página muestra con sus dos filtros)
  - **[002]:** Área cambiada entre dos exportaciones (asegurar que cada archivo usa los filtros de la página desde la que se exporta y no los últimos usados)
  - **[003]:** Filtros que no coinciden con ningún dato (impedir que un resultado vacío termine en un error o en un archivo con todos los datos)
  - **[004]:** Filtros con valores manipulados en la petición de exportar (prevenir un error del servidor o un archivo con más datos que los pedidos ante una fecha mal formada, un periodo invertido o un área que no existe)
  - **[005]:** Periodo manipulado al exportar el calendario (prevenir un error del servidor o un archivo con otras fechas que las pedidas)
- **AC4: Fecha de generación y periodo cubierto:** El archivo generado debe incluir la fecha de generación y el periodo cubierto.
  - **[001]:** Fecha de generación y periodo en los tres formatos (confirmar el flujo principal en que cada archivo dice por sí solo cuándo se generó y qué fechas cubre)
  - **[002]:** Fecha de una exportación nocturna (verificar que la fecha de generación es la de Chile y no la del día siguiente en UTC)
  - **[003]:** Exportación sin haber elegido un periodo (asegurar que el archivo dice qué fechas cubre aunque el administrador no las haya escrito)
  - **[004]:** Fecha nocturna de los indicadores (verificar que los indicadores tampoco llevan la fecha del día siguiente en UTC)
- **AC5: Datos personales fuera de la pantalla:** El archivo no debe incluir datos personales que el rol exportador no pueda ver en pantalla.
  - **[001]:** Calendario con una reserva que tiene un acompañante (confirmar que el archivo no agrega nombres ni correos que el calendario no muestra)
  - **[002]:** Indicadores de un periodo con reservas de una persona identificable (impedir que el archivo de los indicadores, que son cantidades, lleve el detalle de quién pidió la sala)
- **AC6: Registro de cada exportación:** Cada exportación debe quedar registrada con el usuario, la fecha y el contenido exportado.
  - **[001]:** Registro de una exportación del calendario (confirmar el flujo principal en que la exportación queda guardada con quién la hizo, cuándo y qué exportó)
  - **[002]:** Exportación repetida y exportación de otra administradora (garantizar que cada exportación tiene su propio registro, con su usuario y su contenido)
  - **[003]:** Peticiones que no entregan un archivo (impedir que el registro atribuya una exportación a quien solo abrió la página o fue rechazado)
- **AC7: Separación de la historia por formato:** Considerar separar esta historia por formato: tres formatos en una sola historia la hacen difícil de estimar.
  - **[001]:** Mismos datos en los tres formatos con los mismos filtros (asegurar que CSV, Excel y PDF no se contradicen, aunque la historia se separe y cada formato se construya por su cuenta)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_calendario_de_una_semana`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con los dos bloques.
    - Una reserva confirmada de Sofía para el miércoles 2027-04-07, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir el calendario `/configuracion/bloques/` y exportar a CSV el periodo del 2027-04-05 al 2027-04-09
    - y leer las filas del archivo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
    - El archivo tiene la reserva de `"Decanatura"` del lunes 2027-04-05 de 08:10 a 09:40,
    - la del mismo lunes de 09:50 a 11:20
    - y la del miércoles 2027-04-07 de 08:10 a 09:40.
    - No tiene ninguna otra reserva.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. Supuesto: el calendario exportado dice, para cada bloque reservado, la fecha, las horas y el área. El criterio no da la lista de datos, y `/configuracion/bloques/` muestra hoy la jornada y los bloqueos, pero no las reservas, que están en Validación. La reserva de dos bloques detecta un archivo con una fila por solicitud que pierde el segundo bloque.
>
> Depende de ADR-19-01. La decisión dice qué estados cuentan como reserva y qué columnas lleva el archivo.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_extremos_del_periodo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el viernes 2027-04-02, con el bloque de las 08:10.
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - Una reserva confirmada de Sofía para el viernes 2027-04-09, con el bloque de las 08:10.
    - Una reserva confirmada de Sofía para el lunes 2027-04-12, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir el calendario `/configuracion/bloques/` y exportar a CSV el periodo del 2027-04-05 al 2027-04-09
    - y leer las filas del archivo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
    - El archivo tiene la reserva del lunes 2027-04-05
    - y la del viernes 2027-04-09.
    - No tiene la del viernes 2027-04-02
    - ni la del lunes 2027-04-12.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. Supuesto: los dos extremos del periodo se incluyen, como en los indicadores (US-18 AC5-002) y en el historial de resoluciones (US-11 AC3-002).

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_solicitudes_que_no_son_reservas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - Una solicitud rechazada de Sofía para el miércoles 2027-04-07, con el bloque de las 08:10.
    - Una solicitud retirada por Sofía para el jueves 2027-04-08, con el bloque de las 08:10.
    - Una reserva aceptada para el jueves 2027-04-08, con el bloque de las 09:50, que Sofía no confirma.
    - Una reserva de Sofía para el viernes 2027-04-09, con el bloque de las 08:10, que cancela antes de la semana de la reserva.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir el calendario `/configuracion/bloques/` y exportar a CSV el periodo del 2027-04-05 al 2027-04-09
    - y leer las filas del archivo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
    - El archivo tiene la reserva del lunes 2027-04-05.
    - No presenta como reservado ningún bloque del miércoles 2027-04-07,
    - del jueves 2027-04-08
    - ni del viernes 2027-04-09.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. Una solicitud rechazada, retirada, cancelada o no confirmada libera su horario (docs/uso.md, Mis solicitudes). El caso no prohíbe que el archivo las muestre con su estado: solo que las presente como reservas. Las solicitudes en revisión quedan fuera, porque el criterio no dice si son parte del calendario.
>
> Depende de ADR-19-01. La decisión dice qué estados cuentan como reserva.

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_semana_con_un_dia_bloqueado`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el miércoles 2027-04-07, con el bloque de las 08:10.
    - Un bloqueo vigente del viernes 2027-04-02 al martes 2027-04-06, con el motivo Feriado.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir el calendario `/configuracion/bloques/` y exportar a CSV el periodo del 2027-04-05 al 2027-04-09
    - y leer las filas del archivo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
    - El archivo muestra bloqueados el lunes 2027-04-05 y el martes 2027-04-06
    - con el motivo `"Feriado"`, sin distinguir mayúsculas.
    - No muestra bloqueado ningún otro día.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo, las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. Los bloqueos son parte del calendario de todos los roles (US-17 AC2). Una exportación que parte de las solicitudes no los ve. El bloqueo empieza antes del periodo y dura varios días: así se nota una exportación que solo mira su primer día.
>
> Depende de ADR-19-01. La decisión dice cómo se muestra un bloqueo.

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_indicadores_del_dashboard`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques, solo los lunes: de 08:10 a 09:40 y de 09:50 a 11:20.
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con los dos bloques.
    - Una reserva confirmada de Sofía para el lunes 2027-04-12, con el bloque de las 08:10.
    - Una solicitud rechazada de Sofía para el lunes 2027-04-19, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-23,
    - exportar los indicadores a CSV desde esa página
    - y leer las filas del archivo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
    - La tasa de ocupación del archivo es `50 %`: 3 bloques ocupados de 6.
    - En el ranking, `"Decanatura"` tiene 4 bloques solicitados y 3 aprobados.
    - La distribución por estado tiene 2 aprobadas, 1 rechazada, 0 canceladas y 0 inasistencias.
    - El bloque con mayor demanda es el de 08:10 a 09:40, con 3 solicitudes,
    - y el de menor demanda, el de 09:50 a 11:20, con 1.
    - La página de indicadores muestra la misma tasa de ocupación, `50 %`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). Los indicadores son los de US-18 AC1 a AC4 y se calculan con sus mismos supuestos. La jornada tiene solo lunes para que «bloque horario» dé lo mismo en sus dos lecturas (US-18 AC4-001).
>
> ADR-G-32 ya fijó las reglas de cálculo, en horas y con el flujo por etapas (US-18). Los valores esperados de este caso son anteriores: se ajustan al implementar la exportación.
>
> ADR-G-33 fijó una lista más larga que estos cuatro indicadores. Qué se exporta de ella se ajusta al implementar la exportación, con las reglas de ADR-G-32; el caso sigue pendiente.

### [AC1-006]
> **Firma Implementación:** `test_ac1_006_campos_del_periodo_a_exportar`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir el calendario `/configuracion/bloques/`
    - y leer los controles de exportación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Existe un `<label>` para el inicio del periodo
    - vinculado por su `for` a un `<input>` de fecha.
    - Existe un `<label>` para el término del periodo
    - vinculado por su `for` a un `<input>` de fecha.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la administradora de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. Supuesto: el periodo seleccionado se elige con una fecha de inicio y una de término, como en los indicadores (US-18 AC5-006). El criterio no fija los textos de las etiquetas: los escribe quien implemente la exportación, en el mismo pull request (ADR-G-14).

### [AC1-007]
> **Firma Implementación:** `test_ac1_007_exportacion_sin_sesion_o_con_otro_rol`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - El personal de apoyo Pablo Apoyo.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - Un cliente HTTP sin sesión, otro con la sesión de Sofía, otro con la de Valeria y otro con la de Pablo.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Con cada uno de los cuatro clientes, pedir la exportación del calendario del 2027-04-05 al 2027-04-09 en CSV, en Excel y en PDF
    - y la de los indicadores del mismo periodo en los tres formatos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las 24 respuestas retorna código HTTP `200 OK`.
    - Ninguna entrega un archivo adjunto
    - ni contiene el área `"Decanatura"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los clientes HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). El criterio nombra solo al administrador. No fija la respuesta (redirección a la entrada o `403`), solo que no se entregue el archivo. Proteger las páginas y no la dirección de la descarga dejaría los datos a la vista.

### [AC1-008]
> **Firma Implementación:** `test_ac1_008_un_solo_bloque_bloqueado`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - Un bloqueo vigente del martes 2027-04-06, solo del bloque de las 09:50, con el motivo Mantención.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir el calendario `/configuracion/bloques/` y exportar a CSV el periodo del 2027-04-05 al 2027-04-09
    - y leer las filas del archivo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
    - El único bloque bloqueado del archivo es el del martes 2027-04-06 de 09:50 a 11:20.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo, las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La agenda permite bloquear un solo bloque (US-17). El caso falla si el archivo da por bloqueado el día completo o si omite el bloqueo.
>
> Depende de ADR-19-01. La decisión dice qué filas y columnas lleva el calendario exportado.

### [AC1-009]
> **Firma Implementación:** `test_ac1_009_bloque_bloqueado_que_despues_se_quito`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - Un bloqueo vigente del martes 2027-04-06, solo del bloque de las 09:50, con el motivo Mantención.
    - Con el reloj en el martes 2027-04-20 a las 10:00, el bloque de las 09:50 de los martes quitado de la jornada.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir el calendario `/configuracion/bloques/` y exportar a CSV el periodo del 2027-04-05 al 2027-04-09
    - y leer las filas del archivo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
    - El archivo sigue mostrando bloqueado el martes 2027-04-06 de 09:50 a 11:20.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo, las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. El calendario de un periodo pasado usa la vigencia de los bloques (ADR-G-34): con la jornada de hoy, el bloque que se quitó después dejaría de figurar como bloqueado. La vigencia existe desde `37d0a86`.
>
> Depende de ADR-19-01. La decisión dice cómo se muestra un bloqueo.

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_formatos_ofrecidos_en_las_dos_paginas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir el calendario `/configuracion/bloques/`
    - y la página de indicadores,
    - y leer los controles de exportación de cada una.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos respuestas retornan código HTTP `200 OK`.
    - El calendario ofrece exportar en `"CSV"`, en `"Excel"` y en `"PDF"`.
    - Los indicadores ofrecen exportar en `"CSV"`, en `"Excel"` y en `"PDF"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la administradora de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). El criterio dice «al menos»: el caso no prohíbe otros formatos. Supuesto: los tres formatos valen para el calendario y para los indicadores, porque el criterio no los reparte.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_csv_con_comas_y_tildes`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Postgrado, Magíster y Doctorado"` y la solicitante Carla Soto de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Carla para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, exportar a CSV el calendario del 2027-04-05 al 2027-04-09
    - y leer el archivo con un lector de CSV.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`
    - con el tipo de contenido `text/csv`
    - y un archivo adjunto cuyo nombre termina en `.csv`.
    - El contenido se decodifica como UTF-8.
    - El nombre `"Postgrado, Magíster y Doctorado"` ocupa una sola celda.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. El criterio no fija el separador: el lector lo detecta. Supuesto: la codificación es UTF-8, con o sin BOM.

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_excel_con_datos_numericos`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques, solo los lunes: de 08:10 a 09:40 y de 09:50 a 11:20.
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con los dos bloques.
    - Una solicitud rechazada de Sofía para el lunes 2027-04-19, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, exportar a Excel los indicadores del 2027-04-05 al 2027-04-23
    - y abrir el archivo como un libro de Excel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`
    - con el tipo de contenido `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`
    - y un archivo adjunto cuyo nombre termina en `.xlsx`.
    - El libro se abre y tiene una celda con el área `"Decanatura"`.
    - En la fila de esa área, los 3 bloques solicitados y los 2 aprobados son celdas numéricas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). Supuesto: «Excel» es el formato `.xlsx`. El criterio pide Excel «para datos»: un número guardado como texto no se puede sumar ni graficar.
>
> Depende de ADR-19-04. La decisión dice si se acepta una dependencia para escribir `.xlsx`.
>
> ADR-G-32 ya fijó las reglas de cálculo, en horas y con el flujo por etapas (US-18). Los valores esperados de este caso son anteriores: se ajustan al implementar la exportación.

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_pdf_con_los_indicadores`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques, solo los lunes: de 08:10 a 09:40 y de 09:50 a 11:20.
    - Un área activa `"Educación Continua Online"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con los dos bloques.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, exportar a PDF los indicadores del 2027-04-05 al 2027-04-23
    - y extraer el texto del archivo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`
    - con el tipo de contenido `application/pdf`.
    - El contenido empieza con `%PDF`.
    - El texto incluye el área `"Educación Continua Online"`, con su tilde,
    - y la tasa de ocupación, `33 %`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). El caso no exige que el PDF sea un adjunto: el de check-out se abre en otra pestaña (docs/uso.md, Historial administrativo y formulario en PDF). La tasa es 2 bloques ocupados de 6.
>
> ADR-G-32 ya fijó las reglas de cálculo, en horas y con el flujo por etapas (US-18). Los valores esperados de este caso son anteriores: se ajustan al implementar la exportación.

### [AC2-005]
> **Firma Implementación:** `test_ac2_005_texto_que_empieza_como_formula`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa llamada `=HYPERLINK("http://ejemplo.cl","Ver")` y la solicitante Sofía Solicitante de esa área.
    - Otra área activa llamada `@SUM(1+1)`, también de Sofía.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10 y el motivo `=1+1 para el curso`.
    - Una reserva confirmada de Sofía para el martes 2027-04-06, con el bloque de las 08:10 y el área `@SUM(1+1)`.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, exportar a CSV y a Excel el calendario del 2027-04-05 al 2027-04-09
    - y los indicadores del mismo periodo,
    - y leer las celdas de los cuatro archivos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las cuatro respuestas retornan código HTTP `200 OK`.
    - Ninguna celda de los dos CSV empieza con `=`, `+` ni `@`.
    - Ninguna celda de los dos Excel es una fórmula.
    - Los cuatro archivos muestran como texto los nombres de las dos áreas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). Riesgo de seguridad propio de una exportación a planilla (inyección de fórmulas): además de `=`, una planilla ejecuta un texto que empieza con `+` o con `@`. El motivo lo escribe el solicitante; el nombre del área está en los dos contenidos. El caso no exige que el archivo lleve el motivo.
>
> Depende de ADR-19-01. La decisión dice si el archivo lleva el motivo que escribió el solicitante.

### [AC2-006]
> **Firma Implementación:** `test_ac2_006_formato_que_no_existe`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, pedir la exportación del calendario del 2027-04-05 al 2027-04-09 con el formato `exe`
    - y con el formato vacío.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las dos respuestas retorna un error del servidor (`5xx`).
    - Ninguna entrega un archivo adjunto.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la administradora de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. El criterio no dice cómo responder a un formato desconocido. Supuesto: no se entrega un archivo en otro formato sin avisar.

### [AC2-007]
> **Firma Implementación:** `test_ac2_007_formato_que_no_existe_en_los_indicadores`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, pedir la exportación de los indicadores del 2027-04-05 al 2027-04-09 con el formato `exe`
    - y con el formato vacío.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las dos respuestas retorna un error del servidor (`5xx`).
    - Ninguna entrega un archivo adjunto.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la administradora de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). Los indicadores se exportan por otra dirección que el calendario (AC2-006).

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_indicadores_con_rango_y_area`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz, solicitante de la primera, y Sofía Solicitante, de la segunda.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Bruno para el lunes 2027-04-05, con el bloque de las 08:10.
    - Una reserva confirmada de Bruno para el lunes 2027-04-12, con los dos bloques.
    - Una reserva confirmada de Sofía para el martes 2027-04-06, con los dos bloques.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09 y el área `"Decanatura"`,
    - exportar a CSV con el control de esa misma página
    - y leer las filas del archivo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
    - La tasa de ocupación del archivo es `10 %`: 1 bloque ocupado de 10.
    - En el ranking, `"Decanatura"` tiene 1 bloque solicitado y 1 aprobado.
    - El archivo no nombra el área `"Educación Continua Online"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). La exportación se hace con el control de la página ya filtrada, sin volver a escribir los filtros en la petición: así falla si ese control no los lleva. Si se pierde el rango, el ranking sube a 3 bloques; si se pierde el área, la tasa sube a `30 %`. El único filtro documentado del calendario es su periodo, que prueba AC1-002. Los filtros en Excel y en PDF los prueba AC7-001.
>
> ADR-G-32 ya fijó las reglas de cálculo, en horas y con el flujo por etapas (US-18). Los valores esperados de este caso son anteriores: se ajustan al implementar la exportación.
>
> Depende de ADR-19-02. La decisión dice si el archivo nombra las demás unidades cuando hay un área elegida.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_filtros_que_cambian_entre_exportaciones`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz, solicitante de la primera, y Sofía Solicitante, de la segunda.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Bruno para el lunes 2027-04-05, con el bloque de las 08:10.
    - Una reserva confirmada de Sofía para el martes 2027-04-06, con los dos bloques.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores del 2027-04-05 al 2027-04-09 con el área `"Decanatura"`
    - y, en otra pestaña, la del mismo periodo con el área `"Educación Continua Online"`.
    - Exportar a CSV desde la segunda pestaña
    - y después desde la primera.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos exportaciones retornan código HTTP `200 OK`.
    - El archivo de la segunda pestaña tiene la tasa `20 %` y nombra solo a `"Educación Continua Online"`.
    - El archivo de la primera pestaña tiene la tasa `10 %` y nombra solo a `"Decanatura"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). Es la parte «al momento de exportar» del criterio. Si los filtros se guardan en la sesión o el archivo en una caché, la primera pestaña recibe los datos de la segunda.
>
> ADR-G-32 ya fijó las reglas de cálculo, en horas y con el flujo por etapas (US-18). Los valores esperados de este caso son anteriores: se ajustan al implementar la exportación.
>
> Depende de ADR-19-02. La decisión dice si el archivo nombra las demás unidades cuando hay un área elegida.

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_filtros_sin_coincidencias`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz, solicitante de la primera, y Sofía Solicitante, de la segunda.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Bruno para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, exportar a CSV los indicadores del 2027-04-05 al 2027-04-09 con el área `"Educación Continua Online"`
    - y el calendario del 2027-04-19 al 2027-04-23.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos exportaciones retornan código HTTP `200 OK` con un archivo CSV adjunto.
    - El archivo de los indicadores tiene la tasa `0 %`
    - y no nombra el área `"Decanatura"`.
    - El archivo del calendario no tiene ninguna reserva.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). Supuesto: un periodo sin datos se exporta igual, porque «no hubo reservas» también es un dato para un informe.
>
> ADR-G-32 ya fijó las reglas de cálculo, en horas y con el flujo por etapas (US-18). Los valores esperados de este caso son anteriores: se ajustan al implementar la exportación.
>
> Depende de ADR-19-02. La decisión dice si el archivo nombra las demás unidades cuando hay un área elegida.

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_filtros_con_valores_manipulados`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - Una reserva confirmada de Sofía para el lunes 2027-05-10, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, pedir la exportación a CSV de los indicadores con el inicio `2027-13-45`, que no es una fecha,
    - con el periodo invertido, del 2027-04-09 al 2027-04-05,
    - con el identificador de un área que no existe
    - y con el área `abc`, que no es un identificador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las cuatro respuestas retorna un error del servidor (`5xx`).
    - Ninguna contiene el área `"Decanatura"` en un archivo adjunto.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). El criterio no dice qué hacer con un filtro inválido. El caso acepta un aviso o un archivo sin datos, y rechaza ignorar el filtro y exportar lo demás como si se hubiera aplicado. La reserva de mayo está en el mes en curso del reloj: así se nota también un filtro inválido reemplazado por el periodo inicial.
>
> Depende de ADR-19-02. Si se decide rechazar un filtro inválido, la última verificación pasa a ser «Ninguna entrega un archivo adjunto.»

### [AC3-005]
> **Firma Implementación:** `test_ac3_005_periodo_del_calendario_manipulado`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - Una reserva confirmada de Sofía para el lunes 2027-05-10, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, pedir la exportación a CSV del calendario con el inicio `2027-13-45`, que no es una fecha,
    - y con el periodo invertido, del 2027-04-09 al 2027-04-05.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las dos respuestas retorna un error del servidor (`5xx`).
    - Ninguna contiene el área `"Decanatura"` en un archivo adjunto.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. El calendario se exporta por otra dirección que los indicadores (AC3-004), y su único filtro es el periodo. Vale lo mismo: se acepta un aviso o un archivo sin datos.
>
> Depende de ADR-19-02. Si se decide rechazar un filtro inválido, la última verificación pasa a ser «Ninguna entrega un archivo adjunto.»

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_fecha_y_periodo_en_cada_archivo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, exportar el calendario del 2027-04-05 al 2027-04-09 a CSV, a Excel y a PDF
    - y los indicadores del mismo periodo a los tres formatos,
    - y leer el contenido de los seis archivos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las seis exportaciones retornan código HTTP `200 OK`.
    - Los seis archivos incluyen la fecha de generación, `03/05/2027`,
    - el inicio del periodo, `05/04/2027`,
    - y su término, `09/04/2027`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). El criterio dice que el archivo «debe incluir» los datos: se buscan en el contenido, no en el nombre del archivo, que se pierde al renombrarlo. El formato de las fechas no lo fija el criterio; quien implemente la exportación lo ajusta (ADR-G-14).

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_fecha_de_generacion_nocturna`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 23:30, hora de Chile.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, exportar el calendario del 2027-04-05 al 2027-04-09 a CSV, a Excel y a PDF
    - y leer el contenido de los tres archivos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las tres exportaciones retornan código HTTP `200 OK`.
    - Los tres archivos incluyen la fecha de generación `03/05/2027`.
    - Ninguno incluye la fecha `04/05/2027`, que es la de ese momento en UTC.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. A las 23:30 de Chile (UTC−4 en mayo) ya es martes en UTC.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_periodo_sin_elegir_fechas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores sin elegir un periodo,
    - exportar a CSV desde esa página
    - y leer el contenido del archivo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La exportación retorna código HTTP `200 OK` con un archivo CSV adjunto.
    - El archivo incluye la fecha de inicio y la de término del periodo que cubre,
    - que son las mismas que muestra la página.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la administradora de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). La página muestra un periodo aunque no se elija (US-18 AC6-002). El criterio no dice cuál es: el caso solo exige que el archivo diga el mismo.

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_fecha_nocturna_de_los_indicadores`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 23:30, hora de Chile.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, exportar los indicadores del 2027-04-05 al 2027-04-09 a CSV, a Excel y a PDF
    - y leer el contenido de los tres archivos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las tres exportaciones retornan código HTTP `200 OK`.
    - Los tres archivos incluyen la fecha de generación `03/05/2027`.
    - Ninguno incluye la fecha `04/05/2027`, que es la de ese momento en UTC.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). Los indicadores se exportan por otra dirección que el calendario (AC4-002) y pueden calcular su fecha por su cuenta.

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_datos_personales_del_calendario`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área, con el correo `sofia.solicitante@uach.cl`.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10 y la acompañante Marcela Rivas, `marcela.rivas@ejemplo.cl`.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir el calendario `/configuracion/bloques/` en la semana del 2027-04-05
    - y exportar el periodo del 2027-04-05 al 2027-04-09 a CSV, a Excel y a PDF.
    - Leer el contenido completo de los tres archivos, con las hojas y columnas ocultas del Excel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las tres exportaciones retornan código HTTP `200 OK`.
    - Ningún archivo incluye el nombre o el correo de Sofía si el calendario no lo muestra.
    - Ningún archivo incluye el nombre o el correo de Marcela si el calendario no lo muestra.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. Supuesto: «en pantalla» es la página desde la que se exporta, igual que en AC3. La otra lectura es cualquier página del rol: el administrador ve los correos en Usuarios y los acompañantes en Validación, y casi nada quedaría prohibido. El caso compara cada archivo con lo que muestra el calendario, porque el criterio no dice qué datos personales son esos. El nombre y el apellido se buscan por separado, porque pueden ir en columnas distintas; «Solicitante» no se busca solo, porque puede ser el título de una columna.
>
> Depende de ADR-19-02, que dice qué es «en pantalla». Si se acepta ADR-19-01 sin el motivo del solicitante, el caso suma «Ningún archivo incluye el motivo de la solicitud.»

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_datos_personales_de_los_indicadores`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área, con el correo `sofia.solicitante@uach.cl`.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, exportar los indicadores del 2027-04-05 al 2027-04-09 a CSV, a Excel y a PDF.
    - Leer el contenido completo de los tres archivos, con las hojas y columnas ocultas del Excel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las tres exportaciones retornan código HTTP `200 OK`.
    - Ninguno de los tres archivos incluye el nombre `"Sofía"`, con su apellido o sin él,
    - ni el correo `sofia.solicitante@uach.cl`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). Los indicadores de US-18 son cantidades por área, estado y bloque: ninguno nombra a una persona. Un Excel con las solicitudes de origen en otra hoja incumpliría el criterio.
>
> Depende de ADR-19-02. La decisión dice qué es «en pantalla».

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_registro_de_una_exportacion`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, exportar a CSV el calendario del 2027-04-05 al 2027-04-09
    - y leer el registro de exportaciones.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La exportación retorna código HTTP `200 OK`.
    - El registro tiene una sola exportación,
    - hecha por Andrea Muñoz
    - el 2027-05-03 a las 10:00.
    - Su contenido dice que es el calendario,
    - del 2027-04-05 al 2027-04-09,
    - en CSV.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. Supuesto: el «contenido exportado» es qué se exportó, de qué periodo y en qué formato, y no una copia del archivo. El criterio no dice dónde se consulta el registro: quien implemente la exportación ajusta cómo se lee (ADR-G-14).
>
> Depende de ADR-19-03. La decisión dice qué se guarda y quién lo ve.

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_registro_de_varias_exportaciones`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - La administradora Beatriz Rojas con la sesión iniciada en otro cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, exportar dos veces a CSV el calendario del 2027-04-05 al 2027-04-09.
    - Como Beatriz, exportar a PDF los indicadores del mismo periodo con el área `"Decanatura"`.
    - Leer el registro de exportaciones.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las tres exportaciones retornan código HTTP `200 OK`.
    - El registro tiene tres exportaciones.
    - Dos son de Andrea Muñoz, del calendario en CSV.
    - Una es de Beatriz Rojas, de los indicadores en PDF
    - con el área `"Decanatura"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los clientes HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). El criterio dice «cada exportación»: repetir la misma también se registra. Supuesto: los filtros son parte del contenido exportado, porque sin ellos el registro no dice qué datos salieron.
>
> Depende de ADR-19-03. La decisión dice si los filtros son parte de lo que se guarda.

### [AC6-003]
> **Firma Implementación:** `test_ac6_003_peticiones_que_no_exportan`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - La validadora Valeria con la sesión iniciada en otro cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir el calendario `/configuracion/bloques/` y la página de indicadores sin exportar,
    - y pedir la exportación del calendario del 2027-04-05 al 2027-04-09 con el formato `exe`, que no existe.
    - Como Valeria, pedir la exportación a CSV del calendario del 2027-04-05 al 2027-04-09.
    - Leer el registro de exportaciones.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos peticiones de exportar no entregan un archivo adjunto.
    - El registro no tiene ninguna exportación.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los clientes HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). Supuesto: solo es una exportación la que entrega un archivo, y un formato que no existe no lo entrega (AC2-006). Si se quisiera registrar también los intentos rechazados, tendrían que distinguirse de las exportaciones.
>
> Depende de ADR-19-03. La decisión dice si se registran los intentos rechazados.

### [AC7-001]
> **Firma Implementación:** `test_ac7_001_mismos_datos_en_los_tres_formatos`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz, solicitante de la primera, y Sofía Solicitante, de la segunda.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Bruno para el lunes 2027-04-05, con el bloque de las 08:10.
    - Una reserva confirmada de Bruno para el lunes 2027-04-12, con los dos bloques.
    - Una reserva confirmada de Sofía para el martes 2027-04-06, con los dos bloques.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, exportar a CSV, a Excel y a PDF el calendario del 2027-04-05 al 2027-04-09
    - y los indicadores del mismo periodo con el área `"Decanatura"`,
    - y leer el contenido de los seis archivos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las seis exportaciones retornan código HTTP `200 OK`.
    - Los tres archivos del calendario tienen la reserva de `"Decanatura"` del lunes 2027-04-05 a las 08:10
    - y las dos de `"Educación Continua Online"` del martes 2027-04-06, a las 08:10 y a las 09:50.
    - Ninguno de los tres tiene una reserva del lunes 2027-04-12.
    - Los tres archivos de los indicadores tienen la tasa `10 %`
    - y no nombran el área `"Educación Continua Online"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la exportación. La página de indicadores que exportaría sí existe (US-18). El criterio describe una decisión de planificación y no un comportamiento del sistema. Lo que se puede probar es el riesgo de separar la historia: que un formato tenga su propia consulta y deje de coincidir con los otros. Si el equipo separa la historia, este caso se reparte entre las historias nuevas; si retira el criterio, pasa a AC2.
>
> Depende de ADR-19-04. La decisión dice si la historia se separa y cómo.
>
> ADR-G-32 ya fijó las reglas de cálculo, en horas y con el flujo por etapas (US-18). Los valores esperados de este caso son anteriores: se ajustan al implementar la exportación.
>
> Depende de ADR-19-02. La decisión dice si el archivo nombra las demás unidades cuando hay un área elegida.
