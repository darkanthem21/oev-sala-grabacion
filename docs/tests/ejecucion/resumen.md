# Resultados de ejecución

- Fecha de inicio: 2026-12-29.
- Commit: `bf631269ff22a000c1e77cf57aef14b2ec95cd86`.
- Entorno: Python 3.14.10, Django 5.2.18 y PostgreSQL 17.11.
- Comando: `POSTGRES_DB=oev_casos python -m pytest -q --junitxml=oev-resultados.xml`.

Las pruebas ejecutadas son las aprobadas y las falladas. Las omitidas se cuentan aparte.
El detalle recoge el objetivo de cada caso y la prioridad de su etiqueta QA.

| Historia | Documentados | Ejecutados | Aprobados | Fallados | Omitidos | Ficha | Detalle |
|---|---:|---:|---:|---:|---:|---|---|
| US-01 | 51 | 39 | 39 | 0 | 12 | [Ficha](../us-01-inicio-de-sesion.md) | [Detalle](us-01.md) |
| US-02 | 66 | 57 | 56 | 1 | 9 | [Ficha](../us-02-solicitud-de-reserva.md) | [Detalle](us-02.md) |
| US-03 | 20 | 20 | 15 | 5 | 0 | [Ficha](../us-03-notificacion-para-confirmar-la-reserva.md) | [Detalle](us-03.md) |
| US-04 | 32 | 28 | 25 | 3 | 4 | [Ficha](../us-04-panel-de-administrador.md) | [Detalle](us-04.md) |
| US-05 | 26 | 26 | 25 | 1 | 0 | [Ficha](../us-05-definicion-de-areas-academicas.md) | [Detalle](us-05.md) |
| US-06 | 30 | 26 | 24 | 2 | 4 | [Ficha](../us-06-prioridad-entre-areas-y-disputa-hasta-el-corte.md) | [Detalle](us-06.md) |
| US-07 | 32 | 32 | 30 | 2 | 0 | [Ficha](../us-07-panel-de-validacion.md) | [Detalle](us-07.md) |
| US-08 | 42 | 42 | 40 | 2 | 0 | [Ficha](../us-08-gestion-de-roles-y-usuarios.md) | [Detalle](us-08.md) |
| US-09 | 19 | 19 | 19 | 0 | 0 | [Ficha](../us-09-historial-de-solicitudes-para-el-solicitante.md) | [Detalle](us-09.md) |
| US-10 | 21 | 20 | 20 | 0 | 1 | [Ficha](../us-10-historial-de-sanciones-para-el-solicitante.md) | [Detalle](us-10.md) |
| US-11 | 30 | 30 | 30 | 0 | 0 | [Ficha](../us-11-historial-de-solicitudes-validador.md) | [Detalle](us-11.md) |
| US-12 | 44 | 42 | 39 | 3 | 2 | [Ficha](../us-12-historial-de-sanciones-administrador.md) | [Detalle](us-12.md) |
| US-13 | 32 | 16 | 15 | 1 | 16 | [Ficha](../us-13-revisar-reportes-de-incidentes-administrador.md) | [Detalle](us-13.md) |
| US-14 | 26 | 26 | 25 | 1 | 0 | [Ficha](../us-14-bloques-del-personal-de-apoyo.md) | [Detalle](us-14.md) |
| US-15 | 34 | 30 | 29 | 1 | 4 | [Ficha](../us-15-checkout-de-constancia.md) | [Detalle](us-15.md) |
| US-16 | 32 | 29 | 16 | 13 | 3 | [Ficha](../us-16-generar-reporte-de-incidentes-pa.md) | [Detalle](us-16.md) |
| US-17 | 38 | 38 | 32 | 6 | 0 | [Ficha](../us-17-restringir-bloques.md) | [Detalle](us-17.md) |
| US-18 | 30 | 0 | 0 | 0 | 30 | [Ficha](../us-18-indicador-visual-de-ocupacion.md) | [Detalle](us-18.md) |
| US-19 | 30 | 0 | 0 | 0 | 30 | [Ficha](../us-19-exportar-calendario-y-metricas.md) | [Detalle](us-19.md) |
| US-20 | 22 | 22 | 21 | 1 | 0 | [Ficha](../us-20-modificar-el-formulario-de-check-out.md) | [Detalle](us-20.md) |
| Sin ficha | 0 | 113 | 113 | 0 | 0 | — | [Detalle](#pruebas-sin-ficha) |
| **Total** | 657 | 655 | 613 | 42 | 115 | — | — |

Casos sin prueba en el XML: ninguno.

> **Nota de esta corrida.** Los 30 casos de US-18 figuran omitidos porque describen un contrato anterior a la página de indicadores. La página actual la cubren las 102 pruebas de `test_indicadores.py` y `test_vista_indicadores.py`, que aparecen en «Pruebas sin ficha». US-19 no está implementada.

### Motivos de omisión

- Pendiente de implementación (108).
- Decisión de equipo pendiente (ver marcador decision_pendiente) (7).

## Defectos conocidos

El [ADR-G-38](../../adr/adr-general.md#adr-g-38-defectos-conocidos-ci-los-omite-y-se-vigilan-en-producción) autoriza omitir en CI las pruebas marcadas para vigilancia en producción. Esta corrida las incluye. Las causas y prioridades provienen de las observaciones y etiquetas QA.

| Causa | Fallos | Casos y prioridad |
|---|---:|---|
| El calendario incluye el fin de semana | 1 | US-02 AC7-002 (Baja) |
| El plazo de confirmación se calcula en días corridos | 3 | US-03 AC1-001 (Alta), US-03 AC1-006 (Alta), US-04 AC1-005 (Media) |
| La tarea de recordatorios no restringe la hora de envío | 1 | US-03 AC1-002 (Baja) |
| La plantilla de correo omite el motivo y los botones de respuesta | 2 | US-03 AC3-001 (Baja), US-03 AC3-002 (Media) |
| Los cambios de jornada carecen de registro de auditoría | 1 | US-04 AC4-002 (Media) |
| El máximo de bloques genera una marca y permite continuar | 1 | US-04 AC7-003 (Alta) |
| Falta validar identificadores no numéricos | 3 | US-05 AC1-005 (Media), US-12 AC5-008 (Media), US-17 AC5-004 (Media) |
| Mis solicitudes omite información sobre la disputa de un bloque | 2 | US-06 AC7-002 (Media), US-06 AC8-004 (Media) |
| Las solicitudes pendientes no vencen ni generan el aviso de vencimiento | 2 | US-07 AC6-003 (Alta), US-07 AC6-005 (Alta) |
| La reactivación conserva el bloqueo de acceso | 1 | US-08 AC4-006 (Baja) |
| La administración de Django permite modificar el grupo Administrador | 1 | US-08 AC6-002 (Media) |
| El cálculo de fechas excede los límites admitidos | 3 | US-12 AC3-008 (Media), US-14 AC3-003 (Media), US-17 AC1-012 (Media) |
| Las sanciones creadas en la administración de Django no generan avisos | 1 | US-12 AC7-003 (Media) |
| El reporte solo ofrece la descarga de fotos | 1 | US-13 AC3-003 (Media) |
| Falta la vista de bloques terminados sin check-out para administración | 1 | US-15 AC7-002 (Alta) |
| El reporte de incidentes carece de un campo de tipo y de su validación | 5 | US-16 AC2-001 (Alta), US-16 AC2-002 (Alta), US-16 AC3-001 (Alta), US-16 AC3-002 (Alta), US-16 AC4-001 (Alta) |
| Corregir el check-out permite modificar o eliminar incidentes enviados | 3 | US-16 AC6-003 (Media), US-16 AC6-004 (Media), US-16 AC6-006 (Media) |
| Los incidentes nuevos no generan avisos a los administradores | 5 | US-16 AC7-001 (Alta), US-16 AC7-002 (Alta), US-16 AC7-003 (Alta), US-16 AC7-004 (Alta), US-16 AC7-005 (Alta) |
| El formulario acepta un motivo reservado al sistema | 1 | US-17 AC1-011 (Media) |
| Las vistas ocultan los bloques bloqueados | 2 | US-17 AC2-002 (Media), US-17 AC2-003 (Media) |
| La lista visible se limita a ocho bloqueos | 1 | US-17 AC7-004 (Media) |
| Una pregunta puede usar el identificador de la foto final | 1 | US-20 AC4-004 (Media) |

## Pruebas sin ficha

| Módulo | Prueba | Resultado observado | Estado |
|---|---|---|---|
| `test_carga` | `test_la_plantilla_trae_la_columna_unidades` | Conforme a lo esperado | Aprobado |
| `test_carga` | `test_lee_la_columna_unidades` | Conforme a lo esperado | Aprobado |
| `test_carga` | `test_una_planilla_vieja_con_areas_se_sigue_leyendo` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_aceptada_sin_confirmar[NO_HABILITADA]` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_aceptada_sin_confirmar[PENDIENTE]` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_cada_estado_cae_en_su_etapa` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_cada_estado_pertenece_a_una_etapa_y_solo_las_salidas_llevan_color` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_cada_etapa_cuadra_y_lo_que_avanza_entra_a_la_siguiente` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_confirmada_que_no_termina_esta_por_venir` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_confirmada_segun_su_check_out[asistencias0-usada]` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_confirmada_segun_su_check_out[asistencias1-no-asistio]` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_confirmada_segun_su_check_out[asistencias2-sin-registro]` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_confirmada_segun_su_check_out[asistencias3-sin-registro]` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_el_periodo_anterior_tiene_la_misma_duracion[desde0-hasta0-esperado0]` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_el_periodo_anterior_tiene_la_misma_duracion[desde1-hasta1-esperado1]` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_el_periodo_anterior_tiene_la_misma_duracion[desde2-hasta2-esperado2]` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_el_periodo_anterior_tiene_la_misma_duracion[desde3-hasta3-esperado3]` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_el_signo_de_una_diferencia` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_el_tiempo_de_respuesta_va_por_fecha_de_envio_y_sin_los_rechazos_por_conflicto` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_estado_no_hace_consultas_por_solicitud` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_fuera_de_jornada_saca_el_bloque_y_no_al_que_lo_reemplaza` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_la_anticipacion_de_la_cancelacion_no_cuenta_a_la_administracion` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_la_anticipacion_del_envio_cuenta_dias_de_chile` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_la_capacidad_desperdiciada_suma_sus_tres_causas` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_la_grilla_de_la_oferta_cuenta_cada_fecha` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_la_grilla_suma_franjas_de_formas_distintas` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_la_pendiente_que_llega_a_su_fecha_vence` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_la_plantilla_se_ofrece_en_su_dia_mientras_esta_vigente` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_la_serie_va_por_mes_en_periodos_largos` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_la_serie_va_por_semana_y_marca_los_tramos_incompletos` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_la_tasa_de_conflicto_cuenta_pares_bloque_fecha` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_la_tasa_de_paso_de_cada_etapa` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_la_vencida_sale_del_flujo_y_cuenta_en_la_aprobacion` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_las_tres_cancelaciones[None-cancelada-administracion]` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_las_tres_cancelaciones[cancelada_en1-cancelada-a-tiempo]` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_las_tres_cancelaciones[cancelada_en2-cancelada-tarde]` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_lo_que_sigue_en_curso_no_es_una_salida` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_los_incidentes_se_cuentan_por_uso` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_los_incidentes_van_por_mes_con_el_mes_en_curso_incompleto` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_los_meses_de_incidentes_se_colorean_por_umbral_y_con_base_suficiente` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_pendiente_y_retirada` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_prorratear_reparte_los_minutos_por_hora` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_prorratear_una_franja_justa_ocupa_una_celda` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_rechazada_y_rechazada_por_conflicto` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_sin_casos_suficientes_no_hay_diferencia` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_sin_solicitudes_el_flujo_queda_en_cero` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_sin_usos_no_hay_incidentes` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_un_bloque_de_una_semana_se_ofrece_solo_en_su_fecha` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_un_bloque_quitado_se_ofrecia_hasta_el_dia_anterior` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_un_bloqueo_del_dia_saca_toda_la_oferta` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_un_bloqueo_levantado_antes_no_saca_oferta_y_uno_levantado_despues_si` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_un_periodo_que_no_empieza_no_se_compara` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_un_tramo_malo_se_colorea_solo_si_tiene_casos` | Conforme a lo esperado | Aprobado |
| `test_indicadores` | `test_unidades_cuenta_las_solicitudes_emitidas` | Conforme a lo esperado | Aprobado |
| `test_vigencia` | `test_cambiar_cierra_el_viejo_y_el_nuevo_empieza_hoy` | Conforme a lo esperado | Aprobado |
| `test_vigencia` | `test_la_base_rechaza_un_bloque_activo_con_fin_de_vigencia` | Conforme a lo esperado | Aprobado |
| `test_vigencia` | `test_la_base_rechaza_un_bloque_inactivo_sin_fin_de_vigencia` | Conforme a lo esperado | Aprobado |
| `test_vigencia` | `test_quitar_de_todas_las_semanas_cierra_la_vigencia_hoy` | Conforme a lo esperado | Aprobado |
| `test_vigencia` | `test_quitar_una_semana_no_cierra_la_vigencia` | Conforme a lo esperado | Aprobado |
| `test_vigencia` | `test_reponer_crea_un_bloque_nuevo_y_el_quitado_conserva_su_vigencia` | Conforme a lo esperado | Aprobado |
| `test_vigencia` | `test_un_bloque_nuevo_es_vigente_desde_hoy` | Conforme a lo esperado | Aprobado |
| `test_vigencia` | `test_validar_el_bloque_explica_la_vigencia_incoherente` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_clases_de_presion[0-baja-3]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_clases_de_presion[0.5-baja-2]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_clases_de_presion[0.9-media]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_clases_de_presion[1-media]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_clases_de_presion[1.1-alta-1]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_clases_de_presion[5-alta-3]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_con_area_el_numerador_es_del_area_y_la_oferta_es_toda` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_el_administrador_ve_la_pantalla_completa` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_el_encabezado_ordenado_invierte_el_sentido_y_los_demas_parten_de_mayor_a_menor` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_en_un_periodo_largo_la_celda_ofrecida_una_vez_es_poca_oferta` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_en_una_semana_ninguna_celda_es_poca_oferta` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_flujo_del_escenario` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_htmx_recibe_solo_el_contenido` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_la_cabecera_dice_periodo_y_ultimo_check_out` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_la_pantalla_no_hace_consultas_por_solicitud` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_la_ventana_minima_es_la_de_la_jornada_semanal` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_las_aprobadas_del_flujo_son_las_aceptadas_de_unidades` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_las_secciones_sin_indicadores_no_se_muestran` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_los_atajos_son_tres_meses_que_terminan_hoy` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_los_enlaces_de_orden_conservan_los_filtros` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_ocupacion_asignada_confirmada_y_usada` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_otros_roles_no_entran[Personal de apoyo]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_otros_roles_no_entran[Solicitante]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_otros_roles_no_entran[Validador]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_poca_oferta_es_relativa_al_periodo[1-1-False]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_poca_oferta_es_relativa_al_periodo[1-3-True]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_poca_oferta_es_relativa_al_periodo[3-3-False]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_poca_oferta_es_relativa_al_periodo[4-13-True]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_poca_oferta_es_relativa_al_periodo[4-4-False]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_poca_oferta_es_relativa_al_periodo[5-13-False]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_presion_dos_pedidas_sobre_una_ofrecida` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_sin_datos_la_pantalla_lo_dice` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_sin_filtro_muestra_el_mes_en_curso` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_sin_sesion_redirige` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_un_bloque_nocturno_alarga_la_grilla_y_la_hora_vacia_queda_sin_oferta` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_un_feriado_no_hace_poca_oferta_a_las_celdas_de_su_dia` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_un_orden_desconocido_cae_al_de_por_defecto[--aprobadas]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_un_orden_desconocido_cae_al_de_por_defecto[-]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_un_orden_desconocido_cae_al_de_por_defecto[None]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_un_orden_desconocido_cae_al_de_por_defecto[]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_un_orden_desconocido_cae_al_de_por_defecto[area]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_un_orden_desconocido_cae_al_de_por_defecto[tasa]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_un_rango_invertido_muestra_el_error_y_cae_al_mes_en_curso` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_una_celda_sin_oferta_no_tiene_presion` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_una_seccion_sin_indicadores_no_se_muestra` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_unidades_por_horas_aprobadas_ignora_el_filtro` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_unidades_se_ordenan_por_cualquier_columna[-aprobadas-esperado0]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_unidades_se_ordenan_por_cualquier_columna[-nombre-esperado4]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_unidades_se_ordenan_por_cualquier_columna[-usadas-esperado2]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_unidades_se_ordenan_por_cualquier_columna[nombre-esperado3]` | Conforme a lo esperado | Aprobado |
| `test_vista_indicadores` | `test_unidades_se_ordenan_por_cualquier_columna[solicitadas-esperado1]` | Conforme a lo esperado | Aprobado |
