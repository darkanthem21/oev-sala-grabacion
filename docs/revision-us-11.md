# Revisión técnica de US-11: historial de resoluciones

Fecha: 10 de diciembre de 2026. Rama: `benrojasbarahona-auditoria-us-11-historial`.

> **Rutas retiradas después.** La guía manual `1-us-11.md` se enlaza en la versión revisada:
> hoy los casos están en [us-11-historial-de-solicitudes-validador.md](tests/us-11-historial-de-solicitudes-validador.md).
> `test_historial_validacion.py` y `test_parametros.py` ya no existen: los reemplazan
> `src/solicitudes/tests/test_historial_de_resoluciones.py` y
> `src/configuracion/tests/test_panel_de_administrador.py`.

## Alcance y fuentes

Se revisaron las vistas, consultas, formulario de filtros, permisos del
administrador, plantillas, pruebas automatizadas, manual de uso y diagrama de
secuencia. La referencia de implementación es el PR [#48](https://github.com/darkanthem21/oev-sala-grabacion/pull/48),
ya integrado en `main`; este cambio es una auditoría posterior y no vuelve a
implementar esa historia.

El `README.md` identifica la planilla del Drive del equipo como fuente del
backlog oficial. Esa planilla no está versionada ni adjunta al PR #48, cuyo
cuerpo tampoco contiene los criterios de aceptación (mantiene los marcadores
genéricos de la plantilla). Por tanto, las filas T1–T6 de la matriz son los
escenarios nombrados en `test_historial_validacion.py`, no criterios oficiales
reconstruidos. La conformidad formal contra la historia original queda
pendiente de cotejar con esa planilla.

## Matriz de trazabilidad

| Escenario rastreado en las pruebas | Implementación y persistencia | Evidencia automatizada | Manual y diagrama | Resultado |
|---|---|---|---|---|
| T1: mostrar aprobaciones y rechazos de validadores y administrador, sin pendientes ni retiradas, en orden reciente primero | `SolicitudQuerySet.resueltas()` filtra por `resuelta_en` y ordena por fecha e id; `resolver()` y `liberar()` persisten actor y fecha. No se agregó migración: se reutilizan campos existentes. | `test_aparecen_las_resoluciones_de_todos_los_validadores_y_del_admin`, `test_sin_pendientes_ni_retiradas`, `test_la_mas_reciente_primero` | [Manual HV-01](https://github.com/darkanthem21/oev-sala-grabacion/blob/9fb4a919ba98890e524120f18301c24d21e503ce/docs/tests/1-us-11.md#hv-01-listado-filtros-y-paginación); [secuencia](diagramas/us-11/ver-historial.puml) | Cubierto |
| T2: mostrar bloque, decisión, motivo, responsable, fecha y solicitud asignada al perder un tope | `_tabla_resoluciones.html` presenta la consulta y enlaza la asignación. | `test_el_rechazo_por_tope_dice_a_quien_se_asigno` | [Manual HV-01](https://github.com/darkanthem21/oev-sala-grabacion/blob/9fb4a919ba98890e524120f18301c24d21e503ce/docs/tests/1-us-11.md#hv-01-listado-filtros-y-paginación); [manual de uso](uso.md#historial) | Cubierto |
| T3: filtros por fecha, área, decisión y validador; conservar zona horaria de Santiago y advertir un rango invertido | `HistorialValidacionForm.filtrar()` filtra por `resuelta_en__date`; opciones de validador vienen de quienes resolvieron. | `test_cada_filtro_solo`, `test_filtro_por_area`, `test_filtro_por_validador`, `test_filtros_combinados`, `test_la_fecha_es_la_de_santiago`, `test_desde_despues_de_hasta_avisa_y_no_filtra_esa_fecha`, `test_solo_se_ofrecen_los_validadores_que_resolvieron_algo` | [Manual HV-01](https://github.com/darkanthem21/oev-sala-grabacion/blob/9fb4a919ba98890e524120f18301c24d21e503ce/docs/tests/1-us-11.md#hv-01-listado-filtros-y-paginación); [manual de uso](uso.md#historial) | Cubierto |
| T4: paginar manteniendo filtros; detalle solo de solicitudes resueltas y retorno a la misma consulta | `historial_validacion()` pagina; `resolucion()` consulta solo `resueltas()` y construye el retorno con la cadena de consulta. La respuesta parcial o completa distingue las dos cabeceras htmx en `Vary`. | `test_la_paginacion_conserva_los_filtros`, `test_htmx_recibe_solo_la_tabla`, `test_restaurar_historial_htmx_recibe_la_pagina_entera_y_varia_por_cabecera`, `test_el_detalle_muestra_lo_enviado_y_la_resolucion`, `test_no_hay_detalle_de_una_pendiente` | [Manual HV-01 y HV-02](https://github.com/darkanthem21/oev-sala-grabacion/blob/9fb4a919ba98890e524120f18301c24d21e503ce/docs/tests/1-us-11.md); [secuencia](diagramas/us-11/ver-historial.puml) | Cubierto; se corrigió la variación de caché por cabecera |
| T5: `/admin/` no altera una solicitud resuelta ni sus bloques o acompañantes, y conserva permisos sobre pendientes | `SolicitudAdmin` e inlines niegan cambio/borrado en solicitudes con `resuelta_en`; el formulario de relaciones no permite vincular filas a una resuelta. | `test_admin_no_borra_una_resuelta`, `test_admin_no_la_borra_en_lote`, `test_admin_ve_la_resuelta_sin_poder_editarla`, `test_admin_no_toca_sus_bloques_ni_acompanantes_sueltos`, `test_admin_aun_edita_y_borra_una_pendiente` | [Manual HV-03](https://github.com/darkanthem21/oev-sala-grabacion/blob/9fb4a919ba98890e524120f18301c24d21e503ce/docs/tests/1-us-11.md#hv-03-solo-lectura-y-permisos); [manual de uso](uso.md#historial) | Cubierto |
| T6: una aprobación sin motivo no inventa uno | La plantilla muestra `—` para el motivo vacío. | `test_aprobada_sin_motivo_muestra_raya` | [Manual HV-01](https://github.com/darkanthem21/oev-sala-grabacion/blob/9fb4a919ba98890e524120f18301c24d21e503ce/docs/tests/1-us-11.md#hv-01-listado-filtros-y-paginación); [manual de uso](uso.md#historial) | Cubierto |
| Acceso y consulta sin escrituras desde el historial | `puede_validar` restringe historial y detalle; las vistas aceptan solo métodos seguros. | `test_el_solicitante_no_entra`, `test_sin_sesion_no_entra`, `test_el_historial_no_tiene_acciones_que_cambien_datos` | [Manual HV-03](https://github.com/darkanthem21/oev-sala-grabacion/blob/9fb4a919ba98890e524120f18301c24d21e503ce/docs/tests/1-us-11.md#hv-03-solo-lectura-y-permisos) | Cubierto |
| Coste de consulta al crecer el historial | `con_detalle()` precarga área y bloques, junto con `select_related` de solicitante y responsable. | `test_las_consultas_no_crecen_con_las_filas` | No aplica | Cubierto por la prueba de consultas |

## Hallazgos y cambios

1. **Respuesta de htmx no declaraba todas sus variantes de caché.** La ruta
   devolvía la página completa en una restauración de historial, pero declaraba
   solo `Vary: HX-Request`. Como la respuesta también depende de
   `HX-History-Restore-Request`, una caché podía confundir la página completa
   con el fragmento. Se añadió esa cabecera a `Vary` y una prueba de regresión.
2. **Faltaba el caso manual y su entrada de índice.** Se añadió la guía HV-01 a
   HV-03 y se enlazó desde `docs/pruebas.md`. Se explicita que estos casos no
   reemplazan los criterios oficiales ausentes.
3. **Al diagrama de secuencia le faltaba la imagen.** `docs/diagramas.md`
   enlazaba `ver-historial.png`, que nunca se había generado. Se actualizó el
   `.puml` con la variación por cabecera, se generó el PNG y se dejó el enlace.
4. **Cotejo formal con el backlog.** No es posible certificar la correspondencia
   con los AC originales hasta disponer de la planilla externa; no se
   inventaron criterios para cerrar esa brecha.

## Validación ejecutada

Resultados de esta rama, después de incorporar `main`:

- `DB_ENGINE=sqlite3 pytest -q src/solicitudes/tests/test_historial_validacion.py`:
  **33 passed**.
- `DB_ENGINE=sqlite3 pytest -q`: **278 passed, 23 failed**. Los mismos 23
  fallan en `main` sin este cambio y ninguno es de US-11: 20 usan SQL que solo
  acepta PostgreSQL, uno comprueba el `FOR UPDATE` que SQLite no emite, uno es
  la carrera entre dos administradores, que necesita PostgreSQL, y
  `src/configuracion/tests/test_parametros.py::test_ac3_001_independencia_estado_reservas`
  crea bloques de lunes para una reserva de jueves.
- `pytest` contra PostgreSQL: no se ejecutó; no hay un servidor en
  `127.0.0.1:5432` en este equipo.
- `python3 src/manage.py check`: sin problemas identificados.
- Diagrama: `ver-historial.png` generado con PlantUML y revisado; muestra los
  cinco participantes completos.
