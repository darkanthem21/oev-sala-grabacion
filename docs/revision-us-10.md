# Revisión técnica de US-10: sanción del solicitante

Fecha: 10 de diciembre de 2026. Rama: `benrojasbarahona-auditoria-historia-10`.

> **Rutas retiradas después.** Las guías manuales `1-us-XX.md` se enlazan en la versión
> revisada: hoy los casos están en [us-10-historial-de-sanciones-para-el-solicitante.md](tests/us-10-historial-de-sanciones-para-el-solicitante.md).
> Los archivos de prueba de los comandos (`personas/tests/test_sanciones.py`,
> `personas/tests/test_aplicar_sancion.py` y `solicitudes/tests/test_sanciones.py`) ya no
> existen: los reemplazan `src/solicitudes/tests/test_historial_de_sanciones.py` (US-10) y
> `src/uso/tests/test_historial_de_sanciones_administrador.py` (US-12).

## Alcance y referencias

Se contrastaron los criterios de US-10 con `personas`, `solicitudes`, la base
ORM, autorización, manejo de errores, plantillas, pruebas, diagramas y manual.
La revisión se limitó al bloqueo y consulta de sanciones del solicitante; no
incluye el historial administrativo de US-12.

Como referencias de contenido se revisaron las guías de US-09, que no quedó en el
historial del repositorio, y de [US-12](https://github.com/darkanthem21/oev-sala-grabacion/blob/e7384d674ebae8a4eadcdba85ff47793521e4445/docs/tests/1-us-12.md),
que usan casos manuales por criterio con rutas de implementación. US-10 ya sigue
ese formato en [su guía](https://github.com/darkanthem21/oev-sala-grabacion/blob/e7384d674ebae8a4eadcdba85ff47793521e4445/docs/tests/1-us-10.md). Para
diagramas, se siguieron las secuencias PlantUML y PNG junto a su fuente descritas
en `docs/diagramas.md`. El formato de este informe sigue
`docs/revision-us-20.md`.

## Hallazgos y cambios

| Hallazgo | Evidencia y resultado |
|---|---|
| Carrera al crear una solicitud y aplicar una sanción simultáneamente. | `guardar_solicitud_completa()` ahora bloquea la fila de `Usuario` y revalida `sancion_vigente` dentro de la transacción. El alta/edición desde Django Admin comparte el mismo bloqueo: `personas.services.guardar_sancion()` bloquea las cuentas anterior y nueva en orden estable, vuelve a validar y guarda; `services.aplicar()` reutiliza la operación. `test_el_servicio_rechaza_aunque_no_pase_por_la_vista` verifica el rechazo; `test_superusuario_crea_sancion_y_queda_quien` verifica el bloqueo en Admin y `test_admin_muestra_error_si_la_validacion_cambia_al_guardar` comprueba que un conflicto no se guarde y se muestre como error. |
| La documentación apuntaba a un PNG inexistente del diagrama US-10. | Se ajustó la secuencia para mostrar bloqueo, revalidación y commit/rollback; se generó e inspeccionó el PNG junto a su fuente `.puml`. `docs/diagramas.md` vuelve a incluir la imagen y enlaza su fuente. |

No se encontró otro defecto funcional verificable dentro del alcance. La
serialización real con PostgreSQL no pudo ejercitarse localmente; se detalla en
Verificación y límites.

## Trazabilidad de criterios

| Criterio | Estado | Implementación, prueba y documentación |
|---|---|---|
| AC1: mostrar sanción vigente con motivo e inicio/término. | CUMPLE | `src/personas/models.py` (`Sancion.hasta`, `periodo`, `rehabilita`); `src/solicitudes/templates/solicitudes/sancionado.html` y `_tabla_sanciones.html`; `test_formulario_bloqueado_con_motivo_y_fecha_de_regreso`, `test_mis_sanciones_vigente_primero_y_despues_las_pasadas`; [guía de US-10](https://github.com/darkanthem21/oev-sala-grabacion/blob/e7384d674ebae8a4eadcdba85ff47793521e4445/docs/tests/1-us-10.md), `docs/uso.md#mis-sanciones`. |
| AC2: bloquear solicitud y comunicar cuándo se rehabilita. | CUMPLE | `src/solicitudes/views.py` (`_sancionado`, `solicitar_area`, `solicitar`) y `src/solicitudes/services.py` (`guardar_solicitud_completa`); `test_post_directo_al_ultimo_paso_no_crea_la_solicitud`, `test_el_servicio_rechaza_aunque_no_pase_por_la_vista`; prueba visual local tras iniciar sesión; [guía de US-10](https://github.com/darkanthem21/oev-sala-grabacion/blob/e7384d674ebae8a4eadcdba85ff47793521e4445/docs/tests/1-us-10.md); secuencia `docs/diagramas/us-10/solicitar-sancionado.puml` y PNG. |
| AC3: aviso visible tras ingresar y en las páginas del solicitante. | CUMPLE | `src/solicitudes/templates/solicitudes/_base.html` incluye `_aviso_sancion.html`; `test_aviso_visible_en_las_paginas_del_solicitante`, `test_aviso_visible_al_confirmar_asistencia`, `test_sin_sancion_no_hay_aviso`; la franja se observó en el navegador en **Mis sanciones**; `docs/uso.md#mis-sanciones`. |
| AC4: consultar sanciones propias, vigentes y anteriores. | CUMPLE | `src/solicitudes/views.py::mis_sanciones` filtra por `request.user`; `mis_sanciones.html` separa vigente y anteriores; `test_mis_sanciones_vigente_primero_y_despues_las_pasadas`, `test_mis_sanciones_no_muestra_las_de_otro`, `test_mis_sanciones_muestra_el_levantamiento`, `test_mis_sanciones_pide_ingresar`; comprobado en navegador y descrito en `docs/uso.md#mis-sanciones`. |
| AC5: rehabilitación automática al terminar el periodo. | CUMPLE | `src/personas/models.py::SancionQuerySet.vigentes/pasadas` compara con `timezone.localdate()`; `test_vigente_desde_el_primer_dia_hasta_el_dia_de_termino`, `test_deja_de_regir_el_dia_siguiente_al_termino`, `test_rehabilitacion_automatica_a_medianoche`, `test_la_fecha_es_la_de_santiago_y_no_la_utc`, `test_al_dia_siguiente_del_termino_vuelve_a_poder_pedir`; [guía de US-10](https://github.com/darkanthem21/oev-sala-grabacion/blob/e7384d674ebae8a4eadcdba85ff47793521e4445/docs/tests/1-us-10.md), `docs/uso.md#mis-sanciones`. |
| AC6: conservar aprobadas y dejar seguir las solicitudes en revisión. | CUMPLE | `src/personas/models.py` documenta el alcance de la sanción y no se modifica el estado de solicitudes; `test_ac6_la_reserva_aceptada_se_mantiene_y_se_puede_confirmar`, `test_ac6_la_pendiente_queda_igual_y_el_validador_la_puede_aprobar`; [guía de US-10](https://github.com/darkanthem21/oev-sala-grabacion/blob/e7384d674ebae8a4eadcdba85ff47793521e4445/docs/tests/1-us-10.md) y nota de `docs/diagramas/us-10/solicitar-sancionado.puml`. |

## Revisión transversal

- **Datos y ORM:** `Sancion` pertenece a `personas`, mantiene la cuenta con
  `PROTECT`, valida periodo y motivo, y calcula vigencia por fecha local. No se
  modificó el esquema ni se requiere migración. El diagrama relacional existente
  ya representa `personas_sancion`; el diagrama de arquitectura sigue aplicando,
  pues la corrección reutiliza las capas y dependencias existentes.
- **Autorización y privacidad:** las vistas de solicitante usan
  `user_passes_test(es_solicitante)` y `mis_sanciones` consulta solo la cuenta
  autenticada. El acceso administrativo a sanciones conserva sus permisos
  diferenciados entre rol y superusuario.
- **Errores y guardado:** una sanción vigente produce `ValidationError` en el
  servicio; las vistas ya cortan el flujo antes y muestran la pantalla
  explicativa. Las altas y cambios de sanción revalidan tras tomar el bloqueo;
  Django Admin comunica el conflicto como aviso y no persiste el cambio.
- **Frontend y manual:** la vista bloqueada, el historial y la franja común
  coinciden con `docs/uso.md` (“Mis sanciones” y “Sanciones”). Se verificaron en
  navegador con datos sintéticos; no fue necesario modificar el manual de uso ni
  añadir capturas de esas pantallas. Sí se regeneró la captura del diagrama.
- **Atribuciones:** no se hallaron menciones a Claude en los archivos
  modificados; no se alteró autoría legítima.

## Verificación y límites

- Pruebas compatibles con SQLite: **59 aprobadas, 4 deseleccionadas** al correr
  `cd src && DB_ENGINE=sqlite3 python3 -m pytest -q personas/tests/test_sanciones.py solicitudes/tests/test_sanciones.py personas/tests/test_aplicar_sancion.py -k 'not test_panel_lista_solo_las_vigentes and not test_panel_no_levanta_sin_motivo and not test_bloquea_la_fila_de_la_persona_antes_de_revisar and not test_dos_administradores_a_la_vez_dejan_una_sola'`.
- La corrida completa sin filtro, antes de añadir la prueba del camino Admin,
  tuvo **58 aprobadas y 4 fallidas por limitaciones del backend SQLite**, no por
  una comparación equivalente de PostgreSQL:
  dos consultas de la lista administrativa no compilan en SQLite, una prueba
  espera `FOR UPDATE` (que SQLite omite) y la prueba concurrente termina con
  `database table is locked`. Estas cuatro requieren validación PostgreSQL.
- `DB_ENGINE=sqlite3 python3 manage.py check`: sin problemas.
- `DB_ENGINE=sqlite3 python3 manage.py makemigrations --check --dry-run`: sin
  cambios de modelo.
- `python3 -m compileall -q src` y `git diff --check`: sin errores.
- PlantUML generó la imagen del diagrama y se revisó visualmente; el flujo web
  local mostró la pantalla bloqueada tras el ingreso y la franja/historial en
  **Mis sanciones**, con una base temporal y una cuenta sintética.

No fue posible ejecutar las pruebas PostgreSQL: el entorno no tiene Docker,
Podman, `postgres`, `pg_ctl` ni `psql`; la conexión local a `127.0.0.1:5432`
fue rechazada. No se intentó instalar un servicio o acceder a otra base. Tampoco
hay un linter/formateador declarado en `requirements-dev.txt`; se ejecutaron
compilación Python y `git diff --check`. No queda un hallazgo funcional conocido
sin corregir; la integración PostgreSQL sigue pendiente de un entorno disponible.
