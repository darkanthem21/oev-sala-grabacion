# Informe de salud de métricas

| Campo | Valor |
| --- | --- |
| Historia de usuario | US-08: Gestión de roles y usuarios |
| Último commit | de79529 |
| Criterios de aceptación | 6 |
| Fecha del último commit | 2026-12-20 02:55:57 |
| Ejecución de sus tests | 2026-12-21 00:04:22 |
| Tests incluidos | 33 |
| Commits analizados | 66 |
| Referencia de puntuación | Mediana |
| Informe generado | 21-12-2026, 12:08:07 a. m. |

---

## Resumen general de los tests

| Campo | Valor |
| --- | --- |
| Salud global | 93/100 |
| Omitidos | 0 |
| Excluidos por etiqueta | 0 |
| Sin ejecuciones | 0 |

### Consultas duplicadas (top 10)

| # | Test | Duplicadas | Score | Máx. hist. |
| --- | --- | --- | --- | --- |
| 1 | test_ac6_006_asignacion_del_rol_de_administrador | 15 | 0 | 15 |
| 2 | test_ac3_003_cambio_a_un_correo_en_uso | 14 | 0 | 14 |
| 3 | test_ac4_001_desactivacion_y_reactivacion | 14 | 0 | 14 |
| 4 | test_ac3_004_cambio_de_roles_y_acceso | 12 | 0 | 12 |
| 5 | test_ac3_001_edicion_de_nombre_correo_y_roles | 10 | 0 | 10 |
| 6 | test_ac5_001_acceso_a_las_pantallas_de_cada_rol | 9 | 13 | 9 |
| 7 | test_ac4_003_perdida_del_acceso_con_sesion_abierta | 8 | 25 | 8 |
| 8 | test_ac4_004_conservacion_de_reservas_e_historial | 7 | 38 | 7 |
| 9 | test_ac5_003_usuario_con_varios_roles | 7 | 38 | 7 |
| 10 | test_ac4_006_reactivacion_tras_intentos_con_la_cuenta_desactivada | 6 | 50 | 6 |

### Observaciones QA (top 5)

| Test | Prioridad | Comentario |
| --- | --- | --- |
| ac6_002_retiro_del_rol_al_ultimo_administrador | Media | Defecto real en `main` (`d9c19fc`): desde la administración de Django se puede borrar o renombrar el grupo "Administrador", y quedan 0 administradores activos; el panel echa a la ex administradora. Si se borra el grupo de otro rol, el panel crea la cuenta sin ese rol y avisa igual "Creaste la cuenta…".<br>Causa: la regla del último administrador se sostiene en `Usuario.save` y en una señal `m2m_changed`, y `admin.py` deja el registro por defecto de `Group`. Borrar el grupo elimina en cascada sus membresías sin `m2m_changed`, y renombrarlo hace que deje de llamarse `Rol.ADMINISTRADOR`.<br>Corrección: impedir que se borren o renombren los grupos de `Rol`, con un `GroupAdmin` propio de solo lectura o con señales `pre_delete` y `pre_save` sobre `Group`.<br>Impacto: solo el superusuario tiene ese camino y se repara creando de nuevo el grupo y asignándolo; no expone datos. El formulario de usuario de `/admin/` ya frena el retiro del rol y la desactivación. Si el equipo considera pérdida de datos la pérdida de las membresías, sube a Alta. |
| ac1_001_presencia_y_semantica_del_formulario | Baja | Defecto real en `main` (`d9c19fc`): el formulario de cuenta no marca como obligatorio el grupo de roles. El nombre y el correo llevan `required`, pero el grupo "Roles" solo dice "Se puede tener más de uno.", y el error "Elige al menos un rol." aparece recién al enviar.<br>Causa: la plantilla del formulario de cuenta no indica en el `fieldset` de roles que hay que elegir al menos uno.<br>Corrección: agregar al grupo de roles un texto visible que diga que es obligatorio (`aria-required` no es válido en un `fieldset`). Quien lo implemente escribe ese texto literal en el caso, en el `.md` y en el `.py`.<br>Impacto: solo de usabilidad. Hoy el test no lo detecta, porque no hay un texto acordado que afirmar. |
| ac1_005_rol_inexistente_o_reservado | Baja | Defecto real en `main` (`d9c19fc`): con un rol inexistente o reservado, el grupo de roles responde "Escoja una opción válida. Dueño no es una de las opciones disponibles.", el mensaje por defecto de Django. Trata de usted, mientras el resto del formulario tutea ("Elige al menos un rol.").<br>Causa: el campo de roles de `UsuarioForm` no define su propio `error_messages["invalid_choice"]`.<br>Corrección: dar al campo un mensaje propio, tuteando, y actualizar el literal de AC1-005 en el `.md` y en el `.py` en el mismo pull request.<br>Impacto: solo de tono; se ve con un envío manipulado. |
| ac3_001_edicion_de_nombre_correo_y_roles | Baja | Costo evitable en `main` (`d9c19fc`): cada `POST` al panel de una cuenta hace de 2 a 3 consultas que no usa, y 1 más por revisar el correo dos veces.<br>Causa: la vista `usuario` (`personas/views.py`, línea 227) arma `UsuarioForm(instance=cuenta)` antes de mirar la acción y lo descarta en los `POST`; además, `clean_email` (`personas/forms.py`, línea 80, `iexact`) y `validate_unique` del modelo (exacto) revisan los dos el correo.<br>Corrección: armar el formulario de lectura solo en el `GET` y excluir `email` de `validate_unique`, porque `clean_email` ya lo cubre sin distinguir mayúsculas.<br>Impacto: de 3 a 4 consultas menos por guardado. No cambia ninguna validación. |
| ac4_002_ingreso_con_cuenta_desactivada | Baja | Costo evitable desde `2aa7fc9` hasta hoy: cada ingreso fallido de una cuenta desactivada hace un `SELECT … FOR UPDATE` sobre los administradores activos (8 consultas en vez de 7), aunque la cuenta no sea administradora.<br>Causa: `Usuario.save` (`personas/models.py`, línea 153) llama a `impedir_quedar_sin_administrador` para toda cuenta inactiva, y el ingreso fallido guarda el contador de intentos.<br>Corrección: revisar la regla solo si la cuenta tiene el rol de administrador y su estado cambia.<br>Impacto: una consulta y un bloqueo de filas menos en cada ingreso fallido de una cuenta desactivada. La regla del último administrador no cambia. |

### Evolución de ejecuciones por commit

| Commit | Fecha | Ejecutados |
| --- | --- | --- |
| `e940d8f` | 2026-08-31 | 33 |
| `53e9928` | 2026-09-08 | 33 |
| `f357707` | 2026-09-08 | 33 |
| `02652a7` | 2026-09-08 | 33 |
| `52134d7` | 2026-09-08 | 33 |
| `236d796` | 2026-09-08 | 33 |
| `812240f` | 2026-09-22 | 33 |
| `ee7f036` | 2026-09-22 | 33 |
| `47e7649` | 2026-09-22 | 33 |
| `435667d` | 2026-09-26 | 33 |
| `ca284f5` | 2026-09-26 | 33 |
| `7bb0010` | 2026-09-28 | 33 |
| `945a7bd` | 2026-09-28 | 33 |
| `283a6c6` | 2026-09-29 | 33 |
| `56b1819` | 2026-10-02 | 33 |
| `aacc396` | 2026-10-02 | 33 |
| `f6ba198` | 2026-10-03 | 33 |
| `c439918` | 2026-10-04 | 33 |
| `fb76168` | 2026-10-04 | 33 |
| `dc057b4` | 2026-10-04 | 33 |
| `23d383d` | 2026-10-04 | 33 |
| `b7b9a84` | 2026-10-04 | 33 |
| `78208b6` | 2026-10-05 | 33 |
| `124ae67` | 2026-10-05 | 33 |
| `73fdaab` | 2026-10-05 | 33 |
| `4ce86c7` | 2026-10-05 | 33 |
| `c199a04` | 2026-10-05 | 33 |
| `9e699cd` | 2026-10-05 | 33 |
| `09db5d1` | 2026-10-06 | 33 |
| `528b490` | 2026-10-06 | 33 |
| `45106e9` | 2026-10-09 | 33 |
| `27d62e3` | 2026-10-09 | 33 |
| `f8fdf0a` | 2026-10-09 | 33 |
| `5f0ab22` | 2026-10-09 | 33 |
| `5980ffd` | 2026-10-09 | 33 |
| `94b675a` | 2026-10-09 | 33 |
| `2865189` | 2026-10-20 | 33 |
| `0036d3b` | 2026-10-30 | 33 |
| `8d11c4c` | 2026-11-02 | 33 |
| `da01bef` | 2026-11-02 | 33 |
| `29a9106` | 2026-11-02 | 33 |
| `48375c8` | 2026-11-02 | 33 |
| `b906a21` | 2026-11-02 | 33 |
| `b706282` | 2026-11-02 | 33 |
| `e61af05` | 2026-11-03 | 33 |
| `2aa7fc9` | 2026-11-09 | 33 |
| `be6edc7` | 2026-11-09 | 33 |
| `561bba1` | 2026-11-09 | 33 |
| `d7a12ff` | 2026-11-09 | 33 |
| `72ac1e6` | 2026-11-10 | 33 |
| `0190b2b` | 2026-11-10 | 33 |
| `725d165` | 2026-11-10 | 33 |
| `9d2b77c` | 2026-11-10 | 33 |
| `fe9d8f1` | 2026-11-23 | 33 |
| `50acfac` | 2026-11-23 | 33 |
| `63c714a` | 2026-12-10 | 33 |
| `e6f50ac` | 2026-12-10 | 33 |
| `287be7d` | 2026-12-10 | 33 |
| `69c938b` | 2026-12-15 | 33 |
| `eed76db` | 2026-12-15 | 33 |
| `7770bef` | 2026-12-15 | 33 |
| `d9c19fc` | 2026-12-15 | 33 |
| `0ee34aa` | 2026-12-20 | 33 |
| `5f55e1f` | 2026-12-20 | 33 |
| `758fc2d` | 2026-12-20 | 33 |
| `de79529` | 2026-12-20 | 33 |

---

## Detalle por test

### `test_ac1_001_presencia_y_semantica_del_formulario`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-001] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC1: Creación de usuarios con uno o más roles |
| Descripción del criterio | El administrador puede crear un usuario indicando nombre, correo electrónico y al menos un rol (solicitante, validador, administrador, personal de apoyo; puede tener más de un rol). El administrador no define la contraseña: al crearse la cuenta, la persona recibe un correo para crearla. |
| Descripción del caso de prueba | Presencia, semántica y accesibilidad del formulario de cuenta (garantizar que el formulario ofrece el nombre, el correo y la elección de roles con etiquetas vinculadas a sus campos, y marca como obligatorios los datos exigidos) |
| Nota | Costo explicado: `consultas_lectura` +1 en `fe9d8f1`, porque `es_administrador` pasó a consultar el rol (regla del primer administrador de esta historia). Es un costo de US-08 y no lleva ajuste. Si el caso abre el historial de validación, una de las dos lecturas de ese historial es evitable (Observación QA de US-07 AC3-001). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0179 | 0.017 | 0.0179 | 0.0179 | 0.0179 | Mediana | 0.0183 | 100 |
| Verificación | 0.0001 | 0.0001 | 0.0001 | 0.000143 | 0.0001 | Mediana | 0.0002 | 100 |
| Consultas DB | 4 | 3 | 4 | 3.62 | 4 | Mediana | 4 | 100 |
| Lectura | 4 | 3 | 4 | 3.62 | 4 | Mediana | 4 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.003 | 0.002 | 0.003 | 0.00276 | 0.003 | Mediana | 0.004 | 100 |
| T. DB prom. | 0.0008 | 0.0007 | 0.0008 | 0.000795 | 0.0008 | Mediana | 0.001 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.28 | 0.273 | 0.28 | 0.279 | 0.28 | Mediana | 0.282 | 100 |
| Mem. final | 0.267 | 0.26 | 0.267 | 0.266 | 0.267 | Mediana | 0.269 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Defecto real en `main` (`d9c19fc`): el formulario de cuenta no marca como obligatorio el grupo de roles. El nombre y el correo llevan `required`, pero el grupo "Roles" solo dice "Se puede tener más de uno.", y el error "Elige al menos un rol." aparece recién al enviar.<br>Causa: la plantilla del formulario de cuenta no indica en el `fieldset` de roles que hay que elegir al menos uno.<br>Corrección: agregar al grupo de roles un texto visible que diga que es obligatorio (`aria-required` no es válido en un `fieldset`). Quien lo implemente escribe ese texto literal en el caso, en el `.md` y en el `.py`.<br>Impacto: solo de usabilidad. Hoy el test no lo detecta, porque no hay un texto acordado que afirmar. |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0177 | 0.0002 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.273 | 0.26 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0178 | 0.0001 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.274 | 0.262 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0178 | 0.0001 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.274 | 0.261 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0175 | 0.0001 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.275 | 0.263 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0179 | 0.0002 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.275 | 0.262 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0177 | 0.0002 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.278 | 0.265 |
| `725d165` | 2026-11-10 | 3/3 | 0.0177 | 0.0002 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.278 | 0.265 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.017 | 0.0001 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.277 | 0.264 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0182 | 0.0001 | 4 | 4 | 0 | 0.004 | 0.001 | 0.001 | 0 | 0.281 | 0.268 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0182 | 0.0001 | 4 | 4 | 0 | 0.004 | 0.001 | 0.001 | 0 | 0.281 | 0.268 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0181 | 0.0002 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.281 | 0.268 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0181 | 0.0002 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.281 | 0.268 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0181 | 0.0002 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.282 | 0.269 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0183 | 0.0002 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.281 | 0.268 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0183 | 0.0002 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.281 | 0.268 |
| `7770bef` | 2026-12-15 | 5/5 | 0.018 | 0.0001 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.28 | 0.267 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0181 | 0.0001 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.279 | 0.266 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0178 | 0.0001 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.279 | 0.266 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0178 | 0.0001 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.28 | 0.267 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0179 | 0.0001 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.28 | 0.267 |
| `de79529` | 2026-12-20 | 3/3 | 0.0179 | 0.0001 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.28 | 0.267 |

### `test_ac1_002_creacion_con_un_rol`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-002] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC1: Creación de usuarios con uno o más roles |
| Descripción del criterio | El administrador puede crear un usuario indicando nombre, correo electrónico y al menos un rol (solicitante, validador, administrador, personal de apoyo; puede tener más de un rol). El administrador no define la contraseña: al crearse la cuenta, la persona recibe un correo para crearla. |
| Descripción del caso de prueba | Creación de un usuario con un rol (confirmar el flujo principal en que el administrador crea una cuenta activa con nombre, correo y un rol, y la persona recibe el correo para crear su contraseña) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.084 | 0.084 | 0.0856 | 0.0858 | 0.0856 | Mediana | 0.0883 | 100 |
| Verificación | 0.0047 | 0.0047 | 0.0048 | 0.00484 | 0.0048 | Mediana | 0.0051 | 100 |
| Consultas DB | 26 | 26 | 26 | 26 | 26 | Mediana | 26 | 100 |
| Lectura | 22 | 22 | 22 | 22 | 22 | Mediana | 22 | 100 |
| Escritura | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| T. DB total | 0.009 | 0.007 | 0.01 | 0.0101 | 0.01 | Mediana | 0.013 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0004 | 0.00039 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 1 | 1 | 1 | 1 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.704 | 0.704 | 0.705 | 0.879 | 0.705 | Mediana | 2.54 | 100 |
| Mem. final | 0.49 | 0.489 | 0.491 | 0.665 | 0.491 | Mediana | 2.32 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0855 | 0.0047 | 26 | 22 | 4 | 0.01 | 0.0004 | 0.001 | 1 | 0.704 | 0.489 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0866 | 0.0047 | 26 | 22 | 4 | 0.013 | 0.0005 | 0.001 | 1 | 0.704 | 0.49 |
| `561bba1` | 2026-11-09 | 5/5 | 0.088 | 0.0048 | 26 | 22 | 4 | 0.009 | 0.0003 | 0.001 | 1 | 2.54 | 2.32 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0883 | 0.0047 | 26 | 22 | 4 | 0.012 | 0.0005 | 0.001 | 1 | 2.54 | 2.32 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0855 | 0.0049 | 26 | 22 | 4 | 0.012 | 0.0005 | 0.001 | 1 | 0.705 | 0.491 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0857 | 0.0049 | 26 | 22 | 4 | 0.013 | 0.0005 | 0.001 | 1 | 0.706 | 0.491 |
| `725d165` | 2026-11-10 | 3/3 | 0.0857 | 0.0049 | 26 | 22 | 4 | 0.013 | 0.0005 | 0.001 | 1 | 0.705 | 0.491 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0855 | 0.005 | 26 | 22 | 4 | 0.007 | 0.0003 | 0.001 | 1 | 0.705 | 0.491 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0865 | 0.0051 | 26 | 22 | 4 | 0.012 | 0.0005 | 0.001 | 1 | 0.705 | 0.491 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0859 | 0.0048 | 26 | 22 | 4 | 0.012 | 0.0005 | 0.001 | 1 | 0.706 | 0.491 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0856 | 0.0049 | 26 | 22 | 4 | 0.008 | 0.0003 | 0.001 | 1 | 0.705 | 0.49 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0856 | 0.0049 | 26 | 22 | 4 | 0.008 | 0.0003 | 0.001 | 1 | 0.705 | 0.491 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0856 | 0.0049 | 26 | 22 | 4 | 0.008 | 0.0003 | 0.001 | 1 | 0.706 | 0.491 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0856 | 0.0048 | 26 | 22 | 4 | 0.01 | 0.0004 | 0.001 | 1 | 0.706 | 0.491 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0856 | 0.0048 | 26 | 22 | 4 | 0.01 | 0.0004 | 0.001 | 1 | 0.706 | 0.491 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0851 | 0.0048 | 26 | 22 | 4 | 0.01 | 0.0004 | 0.001 | 1 | 0.704 | 0.489 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0854 | 0.0048 | 26 | 22 | 4 | 0.009 | 0.0003 | 0.001 | 1 | 0.704 | 0.489 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.086 | 0.0049 | 26 | 22 | 4 | 0.009 | 0.0003 | 0.001 | 1 | 0.705 | 0.489 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.086 | 0.0049 | 26 | 22 | 4 | 0.009 | 0.0003 | 0.001 | 1 | 0.705 | 0.49 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.084 | 0.0048 | 26 | 22 | 4 | 0.01 | 0.0004 | 0.001 | 1 | 0.704 | 0.489 |
| `de79529` | 2026-12-20 | 3/3 | 0.084 | 0.0047 | 26 | 22 | 4 | 0.009 | 0.0003 | 0.001 | 1 | 0.704 | 0.49 |

### `test_ac1_003_creacion_con_varios_roles`

| Campo | Valor |
| --- | --- |
| Salud | 90/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-003] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC1: Creación de usuarios con uno o más roles |
| Descripción del criterio | El administrador puede crear un usuario indicando nombre, correo electrónico y al menos un rol (solicitante, validador, administrador, personal de apoyo; puede tener más de un rol). El administrador no define la contraseña: al crearse la cuenta, la persona recibe un correo para crearla. |
| Descripción del caso de prueba | Creación de un usuario con varios roles (verificar que una cuenta puede crearse con más de un rol a la vez y que obtiene el acceso de cada uno) |
| Nota | Abrir la sesión de la cuenta nueva y las dos pantallas va en Ejecución porque el acceso es parte del caso y las reglas del ciclo QA (qa-1, 7.2) no permiten peticiones en Verificación. Su costo, y lo que cambien `/solicitar/` y `/validador/` en otras historias, entra en la salud de este caso.<br><br>Ajuste de salud: El caso abre pantallas de otras historias (`/solicitar/` de US-02, `/validador/` de US-07 o la jornada de bloques), porque el criterio es el acceso a ellas. De la revisión del horario en cada paso del asistente de US-02 (`d7a12ff`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +3, `consultas_lectura` +3, `memoria_peak_mb` +167 KB, `memoria_final_mb` +25 KB, que no son de US-08. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.127 | 0.117 | 0.12 | 0.121 | 0.12 | Mediana | 0.127 | 100 |
| Verificación | 0.001 | 0.001 | 0.001 | 0.00102 | 0.001 | Mediana | 0.0011 | 100 |
| Consultas DB | 62 | 57 | 58 | 58.7 | 58 | Mediana | 62 | 86 |
| Lectura | 51 | 46 | 47 | 47.7 | 47 | Mediana | 51 | 83 |
| Escritura | 11 | 11 | 11 | 11 | 11 | Mediana | 11 | 100 |
| T. DB total | 0.032 | 0.016 | 0.027 | 0.0262 | 0.027 | Mediana | 0.032 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000448 | 0.0005 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 5 | 4 | 4 | 4.1 | ≤2 | Absoluta | 5 | 63 |
| Mem. peak | 1.28 | 1.09 | 1.1 | 1.32 | 1.1 | Mediana | 2.93 | 40 |
| Mem. final | 0.741 | 0.699 | 0.71 | 0.89 | 0.71 | Mediana | 2.54 | 87 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.118 | 0.001 | 57 | 46 | 11 | 0.028 | 0.0005 | 0.002 | 4 | 1.09 | 0.699 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.12 | 0.0011 | 57 | 46 | 11 | 0.029 | 0.0005 | 0.002 | 4 | 1.09 | 0.701 |
| `561bba1` | 2026-11-09 | 5/5 | 0.122 | 0.001 | 57 | 46 | 11 | 0.03 | 0.0005 | 0.002 | 4 | 2.93 | 2.53 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.122 | 0.001 | 58 | 47 | 11 | 0.024 | 0.0004 | 0.002 | 4 | 2.93 | 2.54 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.117 | 0.001 | 58 | 47 | 11 | 0.016 | 0.0003 | 0.002 | 4 | 1.1 | 0.706 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.119 | 0.0011 | 58 | 47 | 11 | 0.021 | 0.0004 | 0.002 | 4 | 1.1 | 0.706 |
| `725d165` | 2026-11-10 | 3/3 | 0.119 | 0.0011 | 58 | 47 | 11 | 0.021 | 0.0004 | 0.002 | 4 | 1.1 | 0.707 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.12 | 0.0011 | 58 | 47 | 11 | 0.026 | 0.0004 | 0.002 | 4 | 1.1 | 0.71 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.12 | 0.001 | 58 | 47 | 11 | 0.023 | 0.0004 | 0.002 | 4 | 1.1 | 0.71 |
| `50acfac` | 2026-11-23 | 3/3 | 0.12 | 0.001 | 58 | 47 | 11 | 0.023 | 0.0004 | 0.002 | 4 | 1.1 | 0.709 |
| `63c714a` | 2026-12-10 | 5/5 | 0.121 | 0.0011 | 58 | 47 | 11 | 0.027 | 0.0005 | 0.002 | 4 | 1.1 | 0.71 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.118 | 0.001 | 58 | 47 | 11 | 0.029 | 0.0005 | 0.002 | 4 | 1.1 | 0.709 |
| `287be7d` | 2026-12-10 | 3/3 | 0.118 | 0.001 | 58 | 47 | 11 | 0.024 | 0.0004 | 0.002 | 4 | 1.1 | 0.712 |
| `69c938b` | 2026-12-15 | 5/5 | 0.12 | 0.001 | 58 | 47 | 11 | 0.028 | 0.0005 | 0.002 | 4 | 1.1 | 0.71 |
| `eed76db` | 2026-12-15 | 3/3 | 0.12 | 0.001 | 58 | 47 | 11 | 0.028 | 0.0005 | 0.002 | 4 | 1.1 | 0.711 |
| `7770bef` | 2026-12-15 | 5/5 | 0.126 | 0.001 | 60 | 49 | 11 | 0.024 | 0.0004 | 0.002 | 4 | 1.27 | 0.734 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.126 | 0.001 | 60 | 49 | 11 | 0.025 | 0.0004 | 0.002 | 4 | 1.27 | 0.734 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.124 | 0.001 | 60 | 49 | 11 | 0.03 | 0.0005 | 0.002 | 4 | 1.27 | 0.734 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.126 | 0.001 | 61 | 50 | 11 | 0.031 | 0.0005 | 0.002 | 4 | 1.27 | 0.735 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.127 | 0.001 | 62 | 51 | 11 | 0.032 | 0.0005 | 0.002 | 5 | 1.28 | 0.739 |
| `de79529` | 2026-12-20 | 3/3 | 0.127 | 0.001 | 62 | 51 | 11 | 0.032 | 0.0005 | 0.002 | 5 | 1.28 | 0.741 |

### `test_ac1_004_creacion_con_datos_faltantes`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-004] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC1: Creación de usuarios con uno o más roles |
| Descripción del criterio | El administrador puede crear un usuario indicando nombre, correo electrónico y al menos un rol (solicitante, validador, administrador, personal de apoyo; puede tener más de un rol). El administrador no define la contraseña: al crearse la cuenta, la persona recibe un correo para crearla. |
| Descripción del caso de prueba | Creación sin nombre, sin correo válido o sin rol (asegurar que se rechaza la cuenta si falta el nombre, el correo no es válido o no se elige ningún rol, indicando cada error junto a su campo y sin guardar nada) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0203 | 0.0199 | 0.0206 | 0.0205 | 0.0206 | Mediana | 0.0208 | 100 |
| Verificación | 0.0007 | 0.0007 | 0.0008 | 0.000752 | 0.0008 | Mediana | 0.0008 | 100 |
| Consultas DB | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| Lectura | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.003 | 0.003 | 0.003 | 0.00305 | 0.003 | Mediana | 0.004 | 100 |
| T. DB prom. | 0.0008 | 0.0008 | 0.0008 | 0.00081 | 0.0008 | Mediana | 0.001 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.308 | 0.304 | 0.309 | 0.308 | 0.309 | Mediana | 0.31 | 100 |
| Mem. final | 0.231 | 0.231 | 0.232 | 0.232 | 0.232 | Mediana | 0.233 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.02 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.304 | 0.231 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0203 | 0.0007 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.306 | 0.232 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0199 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.306 | 0.232 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0207 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.306 | 0.232 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0205 | 0.0007 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.306 | 0.232 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0201 | 0.0007 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.31 | 0.233 |
| `725d165` | 2026-11-10 | 3/3 | 0.0201 | 0.0007 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.309 | 0.233 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0207 | 0.0007 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.309 | 0.232 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0208 | 0.0008 | 4 | 4 | 0 | 0.004 | 0.001 | 0.001 | 0 | 0.31 | 0.233 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0205 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.31 | 0.233 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0207 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.31 | 0.233 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0207 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.31 | 0.233 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0207 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.31 | 0.233 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0206 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.31 | 0.233 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0206 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.309 | 0.232 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0205 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.309 | 0.232 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0206 | 0.0007 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.308 | 0.231 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0208 | 0.0007 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.308 | 0.231 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0208 | 0.0007 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.31 | 0.233 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0205 | 0.0007 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.309 | 0.232 |
| `de79529` | 2026-12-20 | 3/3 | 0.0203 | 0.0007 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.308 | 0.231 |

### `test_ac1_005_rol_inexistente_o_reservado`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-005] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC1: Creación de usuarios con uno o más roles |
| Descripción del criterio | El administrador puede crear un usuario indicando nombre, correo electrónico y al menos un rol (solicitante, validador, administrador, personal de apoyo; puede tener más de un rol). El administrador no define la contraseña: al crearse la cuenta, la persona recibe un correo para crearla. |
| Descripción del caso de prueba | Rol inexistente o reservado en un envío manipulado (impedir que se asigne un rol que no existe, o el de administrador por quien no está autorizado a darlo, aunque se altere el formulario) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0705 | 0.0704 | 0.0715 | 0.0715 | 0.0715 | Mediana | 0.073 | 100 |
| Verificación | 0.0043 | 0.0041 | 0.0043 | 0.00426 | 0.0043 | Mediana | 0.0044 | 100 |
| Consultas DB | 12 | 12 | 12 | 12 | 12 | Mediana | 12 | 100 |
| Lectura | 12 | 12 | 12 | 12 | 12 | Mediana | 12 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.009 | 0.005 | 0.007 | 0.007 | 0.007 | Mediana | 0.009 | 100 |
| T. DB prom. | 0.0008 | 0.0004 | 0.0006 | 0.0006 | 0.0006 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.371 | 0.37 | 0.371 | 0.371 | 0.371 | Mediana | 0.373 | 100 |
| Mem. final | 0.331 | 0.329 | 0.331 | 0.331 | 0.331 | Mediana | 0.332 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Defecto real en `main` (`d9c19fc`): con un rol inexistente o reservado, el grupo de roles responde "Escoja una opción válida. Dueño no es una de las opciones disponibles.", el mensaje por defecto de Django. Trata de usted, mientras el resto del formulario tutea ("Elige al menos un rol.").<br>Causa: el campo de roles de `UsuarioForm` no define su propio `error_messages["invalid_choice"]`.<br>Corrección: dar al campo un mensaje propio, tuteando, y actualizar el literal de AC1-005 en el `.md` y en el `.py` en el mismo pull request.<br>Impacto: solo de tono; se ve con un envío manipulado. |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0709 | 0.0041 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.37 | 0.329 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0721 | 0.0042 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 0 | 0.37 | 0.33 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0718 | 0.0042 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.37 | 0.33 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0724 | 0.0042 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.37 | 0.33 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.073 | 0.0043 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.371 | 0.33 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0724 | 0.0044 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.372 | 0.332 |
| `725d165` | 2026-11-10 | 3/3 | 0.0724 | 0.0044 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.372 | 0.331 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0713 | 0.0043 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.372 | 0.332 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0715 | 0.0043 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.372 | 0.332 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0715 | 0.0043 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.372 | 0.332 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0719 | 0.0043 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.372 | 0.332 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0719 | 0.0043 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.372 | 0.332 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0719 | 0.0043 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.372 | 0.332 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0711 | 0.0042 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.373 | 0.332 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0711 | 0.0042 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.371 | 0.331 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0704 | 0.0042 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.371 | 0.331 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0713 | 0.0043 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.371 | 0.33 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0709 | 0.0042 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 0 | 0.371 | 0.331 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0709 | 0.0042 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 0 | 0.371 | 0.331 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0705 | 0.0043 | 12 | 12 | 0 | 0.009 | 0.0008 | 0.001 | 0 | 0.371 | 0.33 |
| `de79529` | 2026-12-20 | 3/3 | 0.0705 | 0.0043 | 12 | 12 | 0 | 0.009 | 0.0008 | 0.001 | 0 | 0.371 | 0.331 |

### `test_ac1_006_gestion_restringida_al_administrador`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | fe9d8f1 (2026-11-23 12:19:10) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-006] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC1: Creación de usuarios con uno o más roles |
| Descripción del criterio | El administrador puede crear un usuario indicando nombre, correo electrónico y al menos un rol (solicitante, validador, administrador, personal de apoyo; puede tener más de un rol). El administrador no define la contraseña: al crearse la cuenta, la persona recibe un correo para crearla. |
| Descripción del caso de prueba | Gestión de cuentas restringida al administrador (impedir que usuarios sin sesión o sin el rol Administrador vean, creen o editen cuentas, aun enviando la petición directamente) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.067 | 0.0655 | 0.0683 | 0.0677 | 0.0683 | Mediana | 0.069 | 100 |
| Verificación | 0.0017 | 0.0017 | 0.0018 | 0.00178 | 0.0018 | Mediana | 0.0019 | 100 |
| Consultas DB | 60 | 60 | 60 | 60 | 60 | Mediana | 60 | 100 |
| Lectura | 60 | 60 | 60 | 60 | 60 | Mediana | 60 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.019 | 0.002 | 0.018 | 0.0162 | 0.018 | Mediana | 0.025 | 100 |
| T. DB prom. | 0.0003 | 0 | 0.0003 | 0.000269 | 0.0003 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.477 | 0.476 | 0.477 | 0.477 | 0.477 | Mediana | 0.478 | 100 |
| Mem. final | 0.43 | 0.429 | 0.43 | 0.43 | 0.43 | Mediana | 0.431 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.179 | 0.0005 | 106 | 99 | 7 | 0.036 | 0.0003 | 0.001 | 12 | 1.43 | 1.04 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.182 | 0.0004 | 106 | 99 | 7 | 0.037 | 0.0003 | 0.001 | 12 | 1.43 | 1.04 |
| `561bba1` | 2026-11-09 | 0/5 | 0.183 | 0.0005 | 106 | 99 | 7 | 0.042 | 0.0004 | 0.001 | 12 | 3.26 | 2.88 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.183 | 0.0005 | 106 | 99 | 7 | 0.036 | 0.0003 | 0.001 | 12 | 3.26 | 2.88 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.183 | 0.0005 | 106 | 99 | 7 | 0.04 | 0.0004 | 0.001 | 12 | 1.44 | 1.05 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.182 | 0.0005 | 106 | 99 | 7 | 0.037 | 0.0003 | 0.001 | 12 | 1.44 | 1.06 |
| `725d165` | 2026-11-10 | 0/2 | 0.179 | 0.0005 | 106 | 99 | 7 | 0.03 | 0.0003 | 0.002 | 12 | 1.44 | 1.06 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.182 | 0.0005 | 106 | 99 | 7 | 0.044 | 0.0004 | 0.001 | 12 | 1.44 | 1.06 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0683 | 0.0018 | 60 | 60 | 0 | 0.019 | 0.0003 | 0.001 | 0 | 0.477 | 0.43 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0683 | 0.0018 | 60 | 60 | 0 | 0.019 | 0.0003 | 0.001 | 0 | 0.477 | 0.43 |
| `63c714a` | 2026-12-10 | 5/5 | 0.069 | 0.0019 | 60 | 60 | 0 | 0.016 | 0.0003 | 0.001 | 0 | 0.476 | 0.429 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0687 | 0.0019 | 60 | 60 | 0 | 0.016 | 0.0003 | 0.001 | 0 | 0.476 | 0.429 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0687 | 0.0019 | 60 | 60 | 0 | 0.016 | 0.0003 | 0.001 | 0 | 0.476 | 0.429 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0655 | 0.0017 | 60 | 60 | 0 | 0.002 | 0 | 0.001 | 0 | 0.477 | 0.43 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0655 | 0.0017 | 60 | 60 | 0 | 0.002 | 0 | 0.001 | 0 | 0.477 | 0.43 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0684 | 0.0017 | 60 | 60 | 0 | 0.022 | 0.0004 | 0.001 | 0 | 0.478 | 0.431 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0686 | 0.0017 | 60 | 60 | 0 | 0.025 | 0.0004 | 0.001 | 0 | 0.478 | 0.43 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0673 | 0.0018 | 60 | 60 | 0 | 0.018 | 0.0003 | 0.001 | 0 | 0.477 | 0.43 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0673 | 0.0018 | 60 | 60 | 0 | 0.018 | 0.0003 | 0.001 | 0 | 0.477 | 0.43 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.067 | 0.0018 | 60 | 60 | 0 | 0.019 | 0.0003 | 0.001 | 0 | 0.478 | 0.43 |
| `de79529` | 2026-12-20 | 3/3 | 0.067 | 0.0017 | 60 | 60 | 0 | 0.019 | 0.0003 | 0.001 | 0 | 0.477 | 0.43 |

### `test_ac2_001_correo_ya_registrado`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-001] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC2: Correo único en el sistema |
| Descripción del criterio | El correo ingresado en la creación debe ser único en el sistema, si ya existe, la creación se rechaza con un mensaje que lo indique al administrador. |
| Descripción del caso de prueba | Correo ya registrado (asegurar que crear una cuenta con un correo existente se rechaza con un mensaje que lo indique y sin crear la cuenta) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.061 | 0.061 | 0.0616 | 0.0618 | 0.0616 | Mediana | 0.0629 | 100 |
| Verificación | 0.0018 | 0.0018 | 0.0019 | 0.00194 | 0.0019 | Mediana | 0.002 | 100 |
| Consultas DB | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| Lectura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.004 | 0.004 | 0.004 | 0.00405 | 0.004 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0008 | 0.0008 | 0.0008 | 0.00081 | 0.0008 | Mediana | 0.001 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.314 | 0.311 | 0.315 | 0.315 | 0.315 | Mediana | 0.316 | 100 |
| Mem. final | 0.237 | 0.237 | 0.238 | 0.238 | 0.238 | Mediana | 0.239 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0614 | 0.002 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.311 | 0.237 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0623 | 0.0019 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.312 | 0.238 |
| `561bba1` | 2026-11-09 | 5/5 | 0.062 | 0.002 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.312 | 0.237 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0629 | 0.002 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.313 | 0.238 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0624 | 0.002 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.312 | 0.238 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0624 | 0.002 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.316 | 0.239 |
| `725d165` | 2026-11-10 | 3/3 | 0.0624 | 0.002 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.316 | 0.239 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0613 | 0.002 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.315 | 0.238 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0611 | 0.0019 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.316 | 0.239 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0611 | 0.0019 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.316 | 0.239 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0624 | 0.0019 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.316 | 0.239 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0624 | 0.0019 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.316 | 0.238 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0624 | 0.0019 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.316 | 0.239 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0616 | 0.0019 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.316 | 0.239 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0616 | 0.0019 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.316 | 0.238 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0613 | 0.002 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.315 | 0.238 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0616 | 0.0019 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.314 | 0.237 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0614 | 0.002 | 5 | 5 | 0 | 0.005 | 0.001 | 0.001 | 0 | 0.314 | 0.237 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0614 | 0.002 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.315 | 0.238 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.061 | 0.0018 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.315 | 0.238 |
| `de79529` | 2026-12-20 | 3/3 | 0.061 | 0.0018 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.314 | 0.237 |

### `test_ac2_002_correo_con_mayusculas_o_espacios`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-002] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC2: Correo único en el sistema |
| Descripción del criterio | El correo ingresado en la creación debe ser único en el sistema, si ya existe, la creación se rechaza con un mensaje que lo indique al administrador. |
| Descripción del caso de prueba | Correo repetido con otra capitalización o con espacios (verificar que el correo se compara sin distinguir mayúsculas ni espacios laterales, de modo que no existan dos cuentas para la misma dirección) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.069 | 0.069 | 0.0702 | 0.0702 | 0.0702 | Mediana | 0.0716 | 100 |
| Verificación | 0.0042 | 0.0041 | 0.0042 | 0.00423 | 0.0042 | Mediana | 0.0043 | 100 |
| Consultas DB | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| Lectura | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.006 | 0.006 | 0.006 | 0.00648 | 0.006 | Mediana | 0.007 | 100 |
| T. DB prom. | 0.0006 | 0.0006 | 0.0006 | 0.000648 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.368 | 0.366 | 0.368 | 0.368 | 0.368 | Mediana | 0.37 | 100 |
| Mem. final | 0.328 | 0.326 | 0.328 | 0.328 | 0.328 | Mediana | 0.33 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0705 | 0.0041 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 0 | 0.366 | 0.326 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0709 | 0.0042 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 0 | 0.367 | 0.327 |
| `561bba1` | 2026-11-09 | 5/5 | 0.071 | 0.0041 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 0 | 0.367 | 0.326 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0714 | 0.0041 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 0 | 0.368 | 0.327 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0716 | 0.0042 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 0 | 0.369 | 0.328 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0711 | 0.0043 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 0 | 0.369 | 0.328 |
| `725d165` | 2026-11-10 | 3/3 | 0.0711 | 0.0043 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 0 | 0.368 | 0.328 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.07 | 0.0043 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 0 | 0.369 | 0.328 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0701 | 0.0043 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 0 | 0.369 | 0.329 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0701 | 0.0043 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 0 | 0.37 | 0.33 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0703 | 0.0043 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 0 | 0.37 | 0.329 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0703 | 0.0043 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 0 | 0.369 | 0.329 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0703 | 0.0043 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 0 | 0.369 | 0.329 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0694 | 0.0042 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 0 | 0.369 | 0.329 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0694 | 0.0042 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 0 | 0.369 | 0.329 |
| `7770bef` | 2026-12-15 | 5/5 | 0.069 | 0.0043 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 0 | 0.368 | 0.328 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0695 | 0.0042 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 0 | 0.368 | 0.328 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0702 | 0.0042 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 0 | 0.367 | 0.327 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0702 | 0.0042 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 0 | 0.368 | 0.328 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.069 | 0.0042 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 0 | 0.368 | 0.328 |
| `de79529` | 2026-12-20 | 3/3 | 0.069 | 0.0042 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 0 | 0.368 | 0.328 |

### `test_ac2_003_correo_de_una_cuenta_desactivada`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-003] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC2: Correo único en el sistema |
| Descripción del criterio | El correo ingresado en la creación debe ser único en el sistema, si ya existe, la creación se rechaza con un mensaje que lo indique al administrador. |
| Descripción del caso de prueba | Correo de una cuenta desactivada (comprobar que el correo de una cuenta desactivada también se considera en uso) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0594 | 0.0593 | 0.0599 | 0.0601 | 0.0599 | Mediana | 0.0609 | 100 |
| Verificación | 0.0027 | 0.0027 | 0.0028 | 0.00278 | 0.0028 | Mediana | 0.0029 | 100 |
| Consultas DB | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| Lectura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.005 | 0.004 | 0.004 | 0.00429 | 0.004 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.001 | 0.0008 | 0.0008 | 0.000857 | 0.0008 | Mediana | 0.001 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.306 | 0.306 | 0.307 | 0.307 | 0.307 | Mediana | 0.307 | 100 |
| Mem. final | 0.236 | 0.235 | 0.237 | 0.237 | 0.237 | Mediana | 0.238 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0599 | 0.0027 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.235 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0604 | 0.0028 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.236 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0603 | 0.0027 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.236 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0609 | 0.0028 | 5 | 5 | 0 | 0.005 | 0.001 | 0.001 | 0 | 0.307 | 0.237 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0606 | 0.0028 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.237 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0607 | 0.0028 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.237 |
| `725d165` | 2026-11-10 | 3/3 | 0.0607 | 0.0028 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.237 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0599 | 0.0029 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.236 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0599 | 0.0028 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.237 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0599 | 0.0028 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.238 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0605 | 0.0028 | 5 | 5 | 0 | 0.005 | 0.001 | 0.001 | 0 | 0.307 | 0.238 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0605 | 0.0028 | 5 | 5 | 0 | 0.005 | 0.001 | 0.001 | 0 | 0.307 | 0.237 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0605 | 0.0028 | 5 | 5 | 0 | 0.005 | 0.001 | 0.001 | 0 | 0.307 | 0.237 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0597 | 0.0027 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.238 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0597 | 0.0027 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.237 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0593 | 0.0028 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.306 | 0.236 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.06 | 0.0029 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.306 | 0.236 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0599 | 0.0028 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.306 | 0.236 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0599 | 0.0028 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.236 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0594 | 0.0027 | 5 | 5 | 0 | 0.005 | 0.001 | 0.001 | 0 | 0.306 | 0.236 |
| `de79529` | 2026-12-20 | 3/3 | 0.0594 | 0.0027 | 5 | 5 | 0 | 0.005 | 0.001 | 0.001 | 0 | 0.306 | 0.236 |

### `test_ac2_004_creaciones_simultaneas`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-004] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC2: Correo único en el sistema |
| Descripción del criterio | El correo ingresado en la creación debe ser único en el sistema, si ya existe, la creación se rechaza con un mensaje que lo indique al administrador. |
| Descripción del caso de prueba | Creaciones simultáneas con el mismo correo (garantizar que dos envíos a la vez con el mismo correo dejan una sola cuenta y el otro recibe el mensaje de correo en uso) |
| Nota | La carrera se reproduce de forma determinista: el formulario ya pasó la revisión de correo único cuando el otro envío guarda la cuenta. Así se prueba la red de seguridad de `services.guardar_usuario` (captura del `IntegrityError` del índice único) sin depender de hilos. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0052 | 0.0048 | 0.0053 | 0.00532 | 0.0053 | Mediana | 0.0059 | 100 |
| Verificación | 0.001 | 0.001 | 0.001 | 0.00101 | 0.001 | Mediana | 0.0011 | 100 |
| Consultas DB | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| Lectura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.002 | 0.002 | 0.002 | 0.00205 | 0.002 | Mediana | 0.003 | 100 |
| T. DB prom. | 0.0004 | 0.0004 | 0.0004 | 0.00041 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.0374 | 0.0371 | 0.0373 | 0.0373 | 0.0373 | Mediana | 0.0374 | 100 |
| Mem. final | 0.0254 | 0.0252 | 0.0254 | 0.0254 | 0.0254 | Mediana | 0.0255 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0059 | 0.001 | 5 | 2 | 3 | 0.003 | 0.0006 | 0.001 | 0 | 0.0372 | 0.0253 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0056 | 0.001 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0374 | 0.0255 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0057 | 0.001 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0371 | 0.0252 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0057 | 0.001 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0373 | 0.0254 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0054 | 0.001 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0373 | 0.0254 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0054 | 0.001 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0373 | 0.0254 |
| `725d165` | 2026-11-10 | 3/3 | 0.0054 | 0.001 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0373 | 0.0253 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0048 | 0.001 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0374 | 0.0255 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0051 | 0.001 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0374 | 0.0255 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0051 | 0.001 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0373 | 0.0254 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0053 | 0.0011 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0373 | 0.0254 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0052 | 0.0011 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0374 | 0.0255 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0052 | 0.0011 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0374 | 0.0255 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0051 | 0.001 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0374 | 0.0255 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0051 | 0.001 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0374 | 0.0255 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0054 | 0.001 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0373 | 0.0253 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0052 | 0.001 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0373 | 0.0254 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0054 | 0.001 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0372 | 0.0253 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0053 | 0.001 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0374 | 0.0255 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0052 | 0.001 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0372 | 0.0253 |
| `de79529` | 2026-12-20 | 3/3 | 0.0052 | 0.001 | 5 | 2 | 3 | 0.002 | 0.0004 | 0.001 | 0 | 0.0374 | 0.0254 |

### `test_ac3_001_edicion_de_nombre_correo_y_roles`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-001] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC3: Edición de usuarios |
| Descripción del criterio | El administrador puede modificar nombre, correo y roles de un usuario existente. Se aplican las mismas validaciones que AC1 y AC2. |
| Descripción del caso de prueba | Edición de nombre, correo y roles (confirmar que el administrador puede cambiar estos datos de una cuenta existente y que quedan guardados) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0927 | 0.0912 | 0.0934 | 0.0933 | 0.0934 | Mediana | 0.0946 | 100 |
| Verificación | 0.0043 | 0.0042 | 0.0044 | 0.0044 | 0.0044 | Mediana | 0.0045 | 100 |
| Consultas DB | 39 | 39 | 39 | 39 | 39 | Mediana | 39 | 100 |
| Lectura | 34 | 34 | 34 | 34 | 34 | Mediana | 34 | 100 |
| Escritura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.016 | 0.011 | 0.015 | 0.0155 | 0.015 | Mediana | 0.022 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0004 | 0.000405 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 10 | 10 | 10 | 10 | ≤2 | Absoluta | 10 | 0 |
| Mem. peak | 0.506 | 0.505 | 0.506 | 0.506 | 0.506 | Mediana | 0.507 | 100 |
| Mem. final | 0.299 | 0.296 | 0.297 | 0.297 | 0.297 | Mediana | 0.299 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Costo evitable en `main` (`d9c19fc`): cada `POST` al panel de una cuenta hace de 2 a 3 consultas que no usa, y 1 más por revisar el correo dos veces.<br>Causa: la vista `usuario` (`personas/views.py`, línea 227) arma `UsuarioForm(instance=cuenta)` antes de mirar la acción y lo descarta en los `POST`; además, `clean_email` (`personas/forms.py`, línea 80, `iexact`) y `validate_unique` del modelo (exacto) revisan los dos el correo.<br>Corrección: armar el formulario de lectura solo en el `GET` y excluir `email` de `validate_unique`, porque `clean_email` ya lo cubre sin distinguir mayúsculas.<br>Impacto: de 3 a 4 consultas menos por guardado. No cambia ninguna validación. |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.093 | 0.0043 | 39 | 34 | 5 | 0.011 | 0.0003 | 0.001 | 10 | 0.506 | 0.296 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.094 | 0.0042 | 39 | 34 | 5 | 0.018 | 0.0005 | 0.001 | 10 | 0.507 | 0.297 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0938 | 0.0044 | 39 | 34 | 5 | 0.016 | 0.0004 | 0.001 | 10 | 0.506 | 0.296 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0934 | 0.0043 | 39 | 34 | 5 | 0.015 | 0.0004 | 0.001 | 10 | 0.505 | 0.297 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0925 | 0.0044 | 39 | 34 | 5 | 0.015 | 0.0004 | 0.001 | 10 | 0.507 | 0.297 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0912 | 0.0045 | 39 | 34 | 5 | 0.011 | 0.0003 | 0.001 | 10 | 0.506 | 0.299 |
| `725d165` | 2026-11-10 | 3/3 | 0.0912 | 0.0044 | 39 | 34 | 5 | 0.011 | 0.0003 | 0.001 | 10 | 0.506 | 0.297 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0934 | 0.0045 | 39 | 34 | 5 | 0.017 | 0.0004 | 0.001 | 10 | 0.506 | 0.297 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0938 | 0.0045 | 39 | 34 | 5 | 0.016 | 0.0004 | 0.001 | 10 | 0.507 | 0.298 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0938 | 0.0045 | 39 | 34 | 5 | 0.016 | 0.0004 | 0.001 | 10 | 0.506 | 0.298 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0944 | 0.0044 | 39 | 34 | 5 | 0.015 | 0.0004 | 0.001 | 10 | 0.506 | 0.298 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0944 | 0.0044 | 39 | 34 | 5 | 0.015 | 0.0004 | 0.001 | 10 | 0.505 | 0.298 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0944 | 0.0044 | 39 | 34 | 5 | 0.015 | 0.0004 | 0.001 | 10 | 0.506 | 0.298 |
| `69c938b` | 2026-12-15 | 5/5 | 0.092 | 0.0045 | 39 | 34 | 5 | 0.014 | 0.0004 | 0.001 | 10 | 0.505 | 0.297 |
| `eed76db` | 2026-12-15 | 3/3 | 0.092 | 0.0045 | 39 | 34 | 5 | 0.013 | 0.0003 | 0.001 | 10 | 0.506 | 0.298 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0932 | 0.0045 | 39 | 34 | 5 | 0.015 | 0.0004 | 0.001 | 10 | 0.505 | 0.296 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0946 | 0.0044 | 39 | 34 | 5 | 0.016 | 0.0004 | 0.001 | 10 | 0.506 | 0.297 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0938 | 0.0044 | 39 | 34 | 5 | 0.022 | 0.0006 | 0.001 | 10 | 0.506 | 0.298 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0938 | 0.0044 | 39 | 34 | 5 | 0.02 | 0.0005 | 0.001 | 10 | 0.506 | 0.297 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0932 | 0.0043 | 39 | 34 | 5 | 0.018 | 0.0005 | 0.001 | 10 | 0.506 | 0.297 |
| `de79529` | 2026-12-20 | 3/3 | 0.0927 | 0.0043 | 39 | 34 | 5 | 0.016 | 0.0004 | 0.001 | 10 | 0.506 | 0.299 |

### `test_ac3_002_edicion_con_datos_invalidos`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-002] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC3: Edición de usuarios |
| Descripción del criterio | El administrador puede modificar nombre, correo y roles de un usuario existente. Se aplican las mismas validaciones que AC1 y AC2. |
| Descripción del caso de prueba | Edición con datos inválidos (asegurar que al editar se aplican las mismas validaciones de la creación: nombre obligatorio, correo válido y al menos un rol) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0304 | 0.03 | 0.0303 | 0.0303 | 0.0303 | Mediana | 0.031 | 100 |
| Verificación | 0.0018 | 0.0018 | 0.0019 | 0.00186 | 0.0019 | Mediana | 0.0019 | 100 |
| Consultas DB | 13 | 13 | 13 | 13 | 13 | Mediana | 13 | 100 |
| Lectura | 13 | 13 | 13 | 13 | 13 | Mediana | 13 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.006 | 0.005 | 0.007 | 0.00719 | 0.007 | Mediana | 0.009 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0005 | 0.000548 | 0.0005 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 4 | 4 | 4 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.364 | 0.361 | 0.365 | 0.364 | 0.365 | Mediana | 0.366 | 100 |
| Mem. final | 0.278 | 0.278 | 0.279 | 0.279 | 0.279 | Mediana | 0.28 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0301 | 0.0019 | 13 | 13 | 0 | 0.008 | 0.0006 | 0.001 | 4 | 0.361 | 0.278 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.03 | 0.0019 | 13 | 13 | 0 | 0.008 | 0.0006 | 0.001 | 4 | 0.363 | 0.279 |
| `561bba1` | 2026-11-09 | 5/5 | 0.031 | 0.0019 | 13 | 13 | 0 | 0.005 | 0.0004 | 0.001 | 4 | 0.363 | 0.279 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0305 | 0.0019 | 13 | 13 | 0 | 0.008 | 0.0006 | 0.001 | 4 | 0.363 | 0.279 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0305 | 0.0019 | 13 | 13 | 0 | 0.009 | 0.0007 | 0.001 | 4 | 0.363 | 0.279 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0301 | 0.0019 | 13 | 13 | 0 | 0.006 | 0.0005 | 0.001 | 4 | 0.365 | 0.279 |
| `725d165` | 2026-11-10 | 3/3 | 0.0301 | 0.0019 | 13 | 13 | 0 | 0.006 | 0.0005 | 0.001 | 4 | 0.364 | 0.279 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0304 | 0.0018 | 13 | 13 | 0 | 0.007 | 0.0005 | 0.001 | 4 | 0.365 | 0.279 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0304 | 0.0018 | 13 | 13 | 0 | 0.008 | 0.0006 | 0.001 | 4 | 0.366 | 0.28 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0304 | 0.0018 | 13 | 13 | 0 | 0.008 | 0.0006 | 0.001 | 4 | 0.366 | 0.28 |
| `63c714a` | 2026-12-10 | 5/5 | 0.03 | 0.0018 | 13 | 13 | 0 | 0.007 | 0.0005 | 0.001 | 4 | 0.365 | 0.279 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.03 | 0.0018 | 13 | 13 | 0 | 0.007 | 0.0005 | 0.001 | 4 | 0.366 | 0.28 |
| `287be7d` | 2026-12-10 | 3/3 | 0.03 | 0.0018 | 13 | 13 | 0 | 0.007 | 0.0005 | 0.001 | 4 | 0.365 | 0.279 |
| `69c938b` | 2026-12-15 | 5/5 | 0.03 | 0.0019 | 13 | 13 | 0 | 0.009 | 0.0007 | 0.001 | 4 | 0.366 | 0.28 |
| `eed76db` | 2026-12-15 | 3/3 | 0.03 | 0.0019 | 13 | 13 | 0 | 0.007 | 0.0005 | 0.001 | 4 | 0.366 | 0.28 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0302 | 0.0019 | 13 | 13 | 0 | 0.009 | 0.0007 | 0.001 | 4 | 0.365 | 0.279 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0305 | 0.0019 | 13 | 13 | 0 | 0.006 | 0.0005 | 0.001 | 4 | 0.363 | 0.278 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0303 | 0.0019 | 13 | 13 | 0 | 0.007 | 0.0005 | 0.001 | 4 | 0.364 | 0.278 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0303 | 0.0019 | 13 | 13 | 0 | 0.007 | 0.0005 | 0.001 | 4 | 0.365 | 0.279 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0305 | 0.0018 | 13 | 13 | 0 | 0.006 | 0.0005 | 0.001 | 4 | 0.365 | 0.279 |
| `de79529` | 2026-12-20 | 3/3 | 0.0304 | 0.0018 | 13 | 13 | 0 | 0.006 | 0.0005 | 0.001 | 4 | 0.364 | 0.278 |

### `test_ac3_003_cambio_a_un_correo_en_uso`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-003] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC3: Edición de usuarios |
| Descripción del criterio | El administrador puede modificar nombre, correo y roles de un usuario existente. Se aplican las mismas validaciones que AC1 y AC2. |
| Descripción del caso de prueba | Cambio de correo a uno ya en uso (verificar que no se puede cambiar el correo al de otra cuenta, mientras que conservar el propio no se considera duplicado) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.093 | 0.093 | 0.095 | 0.095 | 0.095 | Mediana | 0.0965 | 100 |
| Verificación | 0.0029 | 0.0029 | 0.003 | 0.00297 | 0.003 | Mediana | 0.003 | 100 |
| Consultas DB | 40 | 40 | 40 | 40 | 40 | Mediana | 40 | 100 |
| Lectura | 37 | 37 | 37 | 37 | 37 | Mediana | 37 | 100 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.022 | 0.014 | 0.019 | 0.019 | 0.019 | Mediana | 0.023 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000471 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 14 | 14 | 14 | 14 | ≤2 | Absoluta | 14 | 0 |
| Mem. peak | 0.699 | 0.697 | 0.699 | 0.699 | 0.699 | Mediana | 0.7 | 100 |
| Mem. final | 0.336 | 0.334 | 0.336 | 0.336 | 0.336 | Mediana | 0.337 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0953 | 0.003 | 40 | 37 | 3 | 0.022 | 0.0005 | 0.001 | 14 | 0.697 | 0.334 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0962 | 0.003 | 40 | 37 | 3 | 0.022 | 0.0005 | 0.001 | 14 | 0.698 | 0.334 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0965 | 0.003 | 40 | 37 | 3 | 0.023 | 0.0006 | 0.001 | 14 | 0.698 | 0.334 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.096 | 0.0029 | 40 | 37 | 3 | 0.021 | 0.0005 | 0.001 | 14 | 0.699 | 0.335 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.095 | 0.0029 | 40 | 37 | 3 | 0.017 | 0.0004 | 0.001 | 14 | 0.697 | 0.334 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.095 | 0.003 | 40 | 37 | 3 | 0.014 | 0.0003 | 0.001 | 14 | 0.7 | 0.337 |
| `725d165` | 2026-11-10 | 3/3 | 0.0948 | 0.003 | 40 | 37 | 3 | 0.014 | 0.0003 | 0.001 | 14 | 0.699 | 0.336 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0945 | 0.003 | 40 | 37 | 3 | 0.02 | 0.0005 | 0.001 | 14 | 0.699 | 0.336 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0954 | 0.003 | 40 | 37 | 3 | 0.018 | 0.0005 | 0.001 | 14 | 0.699 | 0.336 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0954 | 0.003 | 40 | 37 | 3 | 0.018 | 0.0005 | 0.001 | 14 | 0.7 | 0.336 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0954 | 0.0029 | 40 | 37 | 3 | 0.019 | 0.0005 | 0.001 | 14 | 0.699 | 0.336 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0954 | 0.0029 | 40 | 37 | 3 | 0.019 | 0.0005 | 0.001 | 14 | 0.7 | 0.336 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0954 | 0.0029 | 40 | 37 | 3 | 0.019 | 0.0005 | 0.001 | 14 | 0.7 | 0.336 |
| `69c938b` | 2026-12-15 | 5/5 | 0.095 | 0.003 | 40 | 37 | 3 | 0.019 | 0.0005 | 0.001 | 14 | 0.699 | 0.336 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0948 | 0.003 | 40 | 37 | 3 | 0.014 | 0.0003 | 0.001 | 14 | 0.699 | 0.335 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0948 | 0.003 | 40 | 37 | 3 | 0.019 | 0.0005 | 0.001 | 14 | 0.699 | 0.336 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0949 | 0.003 | 40 | 37 | 3 | 0.02 | 0.0005 | 0.001 | 14 | 0.699 | 0.335 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0944 | 0.003 | 40 | 37 | 3 | 0.019 | 0.0005 | 0.001 | 14 | 0.699 | 0.336 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0944 | 0.003 | 40 | 37 | 3 | 0.019 | 0.0005 | 0.001 | 14 | 0.699 | 0.335 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.093 | 0.0029 | 40 | 37 | 3 | 0.022 | 0.0005 | 0.001 | 14 | 0.699 | 0.336 |
| `de79529` | 2026-12-20 | 3/3 | 0.093 | 0.0029 | 40 | 37 | 3 | 0.022 | 0.0005 | 0.001 | 14 | 0.699 | 0.336 |

### `test_ac3_004_cambio_de_roles_y_acceso`

| Campo | Valor |
| --- | --- |
| Salud | 92/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-004] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC3: Edición de usuarios |
| Descripción del criterio | El administrador puede modificar nombre, correo y roles de un usuario existente. Se aplican las mismas validaciones que AC1 y AC2. |
| Descripción del caso de prueba | Cambio de roles y acceso resultante (comprobar que al quitar o agregar un rol la persona pierde o gana el acceso correspondiente en su siguiente acción) |
| Nota | Los `GET` a `/validador/` y a `/apoyo/` son la acción que se prueba y no se pueden llevar a Verificación: lo que esas pantallas cambien en otras historias entra en la salud de este caso.<br><br>Ajuste de salud: El caso abre pantallas de otras historias (`/solicitar/` de US-02, `/validador/` de US-07 o la jornada de bloques), porque el criterio es el acceso a ellas. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +1, `consultas_lectura` +1, `memoria_peak_mb` +96 KB, `memoria_final_mb` +23 KB, que no son de US-08. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_80`, `memoria_final_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.108 | 0.106 | 0.108 | 0.108 | 0.108 | Mediana | 0.111 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 53 | 52 | 52 | 52.3 | 52 | Mediana | 53 | 96 |
| Lectura | 48 | 47 | 47 | 47.3 | 47 | Mediana | 48 | 96 |
| Escritura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.027 | 0.021 | 0.029 | 0.0282 | 0.029 | Mediana | 0.033 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0005 | 0.000543 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 12 | 12 | 12 | 12 | ≤2 | Absoluta | 12 | 0 |
| Mem. peak | 0.826 | 0.722 | 0.726 | 0.753 | 0.726 | Mediana | 0.826 | 49 |
| Mem. final | 0.438 | 0.408 | 0.413 | 0.419 | 0.413 | Mediana | 0.438 | 83 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.107 | 0 | 52 | 47 | 5 | 0.027 | 0.0005 | 0.002 | 12 | 0.722 | 0.408 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.108 | 0 | 52 | 47 | 5 | 0.03 | 0.0006 | 0.002 | 12 | 0.725 | 0.411 |
| `561bba1` | 2026-11-09 | 5/5 | 0.109 | 0 | 52 | 47 | 5 | 0.03 | 0.0006 | 0.002 | 12 | 0.723 | 0.409 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.108 | 0 | 52 | 47 | 5 | 0.025 | 0.0005 | 0.002 | 12 | 0.725 | 0.413 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.108 | 0 | 52 | 47 | 5 | 0.027 | 0.0005 | 0.002 | 12 | 0.723 | 0.411 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.108 | 0 | 52 | 47 | 5 | 0.025 | 0.0005 | 0.002 | 12 | 0.726 | 0.413 |
| `725d165` | 2026-11-10 | 3/3 | 0.108 | 0 | 52 | 47 | 5 | 0.025 | 0.0005 | 0.002 | 12 | 0.726 | 0.412 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.106 | 0 | 52 | 47 | 5 | 0.029 | 0.0006 | 0.002 | 12 | 0.725 | 0.413 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.107 | 0 | 52 | 47 | 5 | 0.03 | 0.0006 | 0.002 | 12 | 0.725 | 0.413 |
| `50acfac` | 2026-11-23 | 3/3 | 0.107 | 0 | 52 | 47 | 5 | 0.03 | 0.0006 | 0.002 | 12 | 0.726 | 0.412 |
| `63c714a` | 2026-12-10 | 5/5 | 0.108 | 0 | 52 | 47 | 5 | 0.025 | 0.0005 | 0.002 | 12 | 0.725 | 0.412 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.107 | 0 | 52 | 47 | 5 | 0.021 | 0.0004 | 0.002 | 12 | 0.726 | 0.412 |
| `287be7d` | 2026-12-10 | 5/5 | 0.107 | 0 | 52 | 47 | 5 | 0.026 | 0.0005 | 0.002 | 12 | 0.726 | 0.413 |
| `69c938b` | 2026-12-15 | 5/5 | 0.106 | 0 | 52 | 47 | 5 | 0.031 | 0.0006 | 0.002 | 12 | 0.725 | 0.412 |
| `eed76db` | 2026-12-15 | 3/3 | 0.106 | 0 | 52 | 47 | 5 | 0.031 | 0.0006 | 0.002 | 12 | 0.726 | 0.412 |
| `7770bef` | 2026-12-15 | 5/5 | 0.109 | 0 | 53 | 48 | 5 | 0.033 | 0.0006 | 0.002 | 12 | 0.821 | 0.434 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.109 | 0 | 53 | 48 | 5 | 0.032 | 0.0006 | 0.002 | 12 | 0.82 | 0.434 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.111 | 0 | 53 | 48 | 5 | 0.029 | 0.0005 | 0.002 | 12 | 0.821 | 0.435 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.109 | 0 | 53 | 48 | 5 | 0.028 | 0.0005 | 0.002 | 12 | 0.821 | 0.435 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.11 | 0 | 53 | 48 | 5 | 0.032 | 0.0006 | 0.002 | 12 | 0.826 | 0.437 |
| `de79529` | 2026-12-20 | 3/3 | 0.108 | 0 | 53 | 48 | 5 | 0.027 | 0.0005 | 0.002 | 12 | 0.826 | 0.438 |

### `test_ac3_005_guardado_sin_cambios`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-005] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC3: Edición de usuarios |
| Descripción del criterio | El administrador puede modificar nombre, correo y roles de un usuario existente. Se aplican las mismas validaciones que AC1 y AC2. |
| Descripción del caso de prueba | Guardado sin cambios (verificar que guardar una cuenta sin modificar nada no altera la cuenta ni registra cambios) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0318 | 0.0314 | 0.032 | 0.032 | 0.032 | Mediana | 0.0326 | 100 |
| Verificación | 0.0049 | 0.0047 | 0.0049 | 0.00485 | 0.0049 | Mediana | 0.005 | 100 |
| Consultas DB | 19 | 19 | 19 | 19 | 19 | Mediana | 19 | 100 |
| Lectura | 19 | 19 | 19 | 19 | 19 | Mediana | 19 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.008 | 0.007 | 0.008 | 0.00857 | 0.008 | Mediana | 0.011 | 100 |
| T. DB prom. | 0.0004 | 0.0004 | 0.0004 | 0.000452 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 3 | 3 | 3 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.447 | 0.447 | 0.448 | 0.448 | 0.448 | Mediana | 0.449 | 100 |
| Mem. final | 0.215 | 0.214 | 0.215 | 0.215 | 0.215 | Mediana | 0.216 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0315 | 0.0047 | 19 | 19 | 0 | 0.007 | 0.0004 | 0.001 | 3 | 0.448 | 0.214 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0314 | 0.0048 | 19 | 19 | 0 | 0.01 | 0.0005 | 0.001 | 3 | 0.448 | 0.214 |
| `561bba1` | 2026-11-09 | 5/5 | 0.032 | 0.005 | 19 | 19 | 0 | 0.008 | 0.0004 | 0.001 | 3 | 0.447 | 0.214 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0319 | 0.0047 | 19 | 19 | 0 | 0.009 | 0.0005 | 0.001 | 3 | 0.449 | 0.215 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.032 | 0.0049 | 19 | 19 | 0 | 0.009 | 0.0005 | 0.001 | 3 | 0.448 | 0.215 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0323 | 0.0049 | 19 | 19 | 0 | 0.008 | 0.0004 | 0.001 | 3 | 0.448 | 0.216 |
| `725d165` | 2026-11-10 | 3/3 | 0.0321 | 0.0049 | 19 | 19 | 0 | 0.008 | 0.0004 | 0.001 | 3 | 0.448 | 0.215 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0324 | 0.0048 | 19 | 19 | 0 | 0.01 | 0.0005 | 0.001 | 3 | 0.448 | 0.215 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0324 | 0.0049 | 19 | 19 | 0 | 0.007 | 0.0004 | 0.001 | 3 | 0.448 | 0.216 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0322 | 0.0049 | 19 | 19 | 0 | 0.007 | 0.0004 | 0.001 | 3 | 0.448 | 0.214 |
| `63c714a` | 2026-12-10 | 5/5 | 0.032 | 0.005 | 19 | 19 | 0 | 0.01 | 0.0005 | 0.001 | 3 | 0.448 | 0.216 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.032 | 0.005 | 19 | 19 | 0 | 0.01 | 0.0005 | 0.001 | 3 | 0.448 | 0.215 |
| `287be7d` | 2026-12-10 | 3/3 | 0.032 | 0.005 | 19 | 19 | 0 | 0.01 | 0.0005 | 0.001 | 3 | 0.448 | 0.215 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0321 | 0.0047 | 19 | 19 | 0 | 0.009 | 0.0005 | 0.001 | 3 | 0.449 | 0.215 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0321 | 0.0047 | 19 | 19 | 0 | 0.009 | 0.0005 | 0.001 | 3 | 0.448 | 0.215 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0326 | 0.0048 | 19 | 19 | 0 | 0.011 | 0.0006 | 0.001 | 3 | 0.447 | 0.214 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0323 | 0.0049 | 19 | 19 | 0 | 0.008 | 0.0004 | 0.001 | 3 | 0.448 | 0.214 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.032 | 0.0047 | 19 | 19 | 0 | 0.007 | 0.0004 | 0.001 | 3 | 0.448 | 0.215 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.032 | 0.0047 | 19 | 19 | 0 | 0.007 | 0.0004 | 0.001 | 3 | 0.448 | 0.215 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0318 | 0.0049 | 19 | 19 | 0 | 0.008 | 0.0004 | 0.001 | 3 | 0.448 | 0.215 |
| `de79529` | 2026-12-20 | 3/3 | 0.0318 | 0.0049 | 19 | 19 | 0 | 0.008 | 0.0004 | 0.001 | 3 | 0.447 | 0.215 |

### `test_ac4_001_desactivacion_y_reactivacion`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-001] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC4: Desactivación de cuentas sin pérdida de historial |
| Descripción del criterio | Al haber un usuario desactivado: no puede iniciar sesión; si lo intenta, ve el mismo mensaje genérico de cualquier error de ingreso (US-01 AC4), para no revelar qué cuentas existen. Si tenía sesión abierta, pierde el acceso en su siguiente acción. La cuenta no se elimina, sus reservas pasadas se conservan sin cambios y siguen apareciendo en el historial de validación y en las sanciones. |
| Descripción del caso de prueba | Desactivación y reactivación de una cuenta (confirmar que el administrador desactiva una cuenta sin eliminarla y que al reactivarla vuelve a entrar con su contraseña, sus roles y sus áreas) |
| Nota | El estado tras desactivar se lee en Ejecución, entre los dos envíos, porque después la cuenta ya está reactivada. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0805 | 0.0774 | 0.0805 | 0.0804 | 0.0805 | Mediana | 0.0829 | 100 |
| Verificación | 0.0061 | 0.006 | 0.0062 | 0.0062 | 0.0062 | Mediana | 0.0064 | 100 |
| Consultas DB | 61 | 61 | 62 | 61.8 | 61 | Mín. especial | 62 | 100 |
| Lectura | 54 | 54 | 55 | 54.8 | 54 | Mín. especial | 55 | 100 |
| Escritura | 7 | 7 | 7 | 7 | 7 | Mediana | 7 | 100 |
| T. DB total | 0.029 | 0.016 | 0.024 | 0.0241 | 0.024 | Mediana | 0.031 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0004 | 0.000395 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 14 | 14 | 14 | 14 | ≤2 | Absoluta | 14 | 0 |
| Mem. peak | 0.833 | 0.832 | 0.838 | 0.838 | 0.838 | Mediana | 0.843 | 100 |
| Mem. final | 0.457 | 0.457 | 0.461 | 0.462 | 0.461 | Mediana | 0.466 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0783 | 0.006 | 62 | 55 | 7 | 0.021 | 0.0003 | 0.001 | 14 | 0.834 | 0.458 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0774 | 0.0062 | 62 | 55 | 7 | 0.025 | 0.0004 | 0.001 | 14 | 0.835 | 0.459 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0799 | 0.0061 | 62 | 55 | 7 | 0.025 | 0.0004 | 0.001 | 14 | 0.835 | 0.458 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0786 | 0.0061 | 62 | 55 | 7 | 0.021 | 0.0003 | 0.001 | 14 | 0.835 | 0.459 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0791 | 0.0064 | 62 | 55 | 7 | 0.016 | 0.0003 | 0.001 | 14 | 0.838 | 0.461 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0791 | 0.0063 | 62 | 55 | 7 | 0.025 | 0.0004 | 0.001 | 14 | 0.838 | 0.461 |
| `725d165` | 2026-11-10 | 3/3 | 0.0791 | 0.0063 | 62 | 55 | 7 | 0.024 | 0.0004 | 0.001 | 14 | 0.838 | 0.461 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0811 | 0.0063 | 62 | 55 | 7 | 0.02 | 0.0003 | 0.001 | 14 | 0.842 | 0.465 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0819 | 0.0062 | 62 | 55 | 7 | 0.024 | 0.0004 | 0.001 | 14 | 0.842 | 0.464 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0819 | 0.0062 | 62 | 55 | 7 | 0.024 | 0.0004 | 0.001 | 14 | 0.843 | 0.466 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0829 | 0.0062 | 62 | 55 | 7 | 0.031 | 0.0005 | 0.001 | 14 | 0.842 | 0.466 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0829 | 0.0062 | 62 | 55 | 7 | 0.031 | 0.0005 | 0.001 | 14 | 0.842 | 0.465 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0829 | 0.0062 | 62 | 55 | 7 | 0.028 | 0.0005 | 0.001 | 14 | 0.842 | 0.464 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0809 | 0.0063 | 62 | 55 | 7 | 0.018 | 0.0003 | 0.001 | 14 | 0.842 | 0.465 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0809 | 0.0063 | 62 | 55 | 7 | 0.018 | 0.0003 | 0.001 | 14 | 0.843 | 0.466 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0812 | 0.0063 | 62 | 55 | 7 | 0.024 | 0.0004 | 0.001 | 14 | 0.841 | 0.464 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0803 | 0.0061 | 62 | 55 | 7 | 0.025 | 0.0004 | 0.001 | 14 | 0.841 | 0.464 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0799 | 0.0062 | 61 | 54 | 7 | 0.024 | 0.0004 | 0.001 | 14 | 0.832 | 0.457 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0799 | 0.0062 | 61 | 54 | 7 | 0.024 | 0.0004 | 0.001 | 14 | 0.834 | 0.459 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0805 | 0.0061 | 61 | 54 | 7 | 0.029 | 0.0005 | 0.001 | 14 | 0.833 | 0.457 |
| `de79529` | 2026-12-20 | 3/3 | 0.0805 | 0.0061 | 61 | 54 | 7 | 0.029 | 0.0005 | 0.001 | 14 | 0.833 | 0.457 |

### `test_ac4_002_ingreso_con_cuenta_desactivada`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-002] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC4: Desactivación de cuentas sin pérdida de historial |
| Descripción del criterio | Al haber un usuario desactivado: no puede iniciar sesión; si lo intenta, ve el mismo mensaje genérico de cualquier error de ingreso (US-01 AC4), para no revelar qué cuentas existen. Si tenía sesión abierta, pierde el acceso en su siguiente acción. La cuenta no se elimina, sus reservas pasadas se conservan sin cambios y siguen apareciendo en el historial de validación y en las sanciones. |
| Descripción del caso de prueba | Ingreso con una cuenta desactivada (verificar que una cuenta desactivada no puede iniciar sesión por ninguna puerta y que ve el mensaje genérico de error de ingreso, sin revelar que la cuenta existe) |
| Nota | Manda US-01 AC4 (ADR-G-01): la cuenta desactivada recibe el mismo mensaje que cualquier error de ingreso, para que una contraseña correcta no revele el estado de la cuenta. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0179 | 0.0174 | 0.0179 | 0.018 | 0.0179 | Mediana | 0.0185 | 100 |
| Verificación | 0.0039 | 0.0038 | 0.0039 | 0.00393 | 0.0039 | Mediana | 0.0041 | 100 |
| Consultas DB | 12 | 12 | 12 | 12 | 12 | Mediana | 12 | 100 |
| Lectura | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.006 | 0.004 | 0.005 | 0.0049 | 0.005 | Mediana | 0.007 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0004 | 0.00039 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 2 | 2 | 2 | 2 | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 0.223 | 0.222 | 0.223 | 0.223 | 0.223 | Mediana | 0.224 | 100 |
| Mem. final | 0.198 | 0.197 | 0.198 | 0.198 | 0.198 | Mediana | 0.2 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Costo evitable desde `2aa7fc9` hasta hoy: cada ingreso fallido de una cuenta desactivada hace un `SELECT … FOR UPDATE` sobre los administradores activos (8 consultas en vez de 7), aunque la cuenta no sea administradora.<br>Causa: `Usuario.save` (`personas/models.py`, línea 153) llama a `impedir_quedar_sin_administrador` para toda cuenta inactiva, y el ingreso fallido guarda el contador de intentos.<br>Corrección: revisar la regla solo si la cuenta tiene el rol de administrador y su estado cambia.<br>Impacto: una consulta y un bloqueo de filas menos en cada ingreso fallido de una cuenta desactivada. La regla del último administrador no cambia. |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.018 | 0.0039 | 12 | 10 | 2 | 0.006 | 0.0005 | 0.001 | 2 | 0.222 | 0.197 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.018 | 0.0039 | 12 | 10 | 2 | 0.005 | 0.0004 | 0.001 | 2 | 0.222 | 0.198 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0185 | 0.0041 | 12 | 10 | 2 | 0.005 | 0.0004 | 0.001 | 2 | 0.222 | 0.197 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0182 | 0.004 | 12 | 10 | 2 | 0.005 | 0.0004 | 0.001 | 2 | 0.222 | 0.198 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0179 | 0.004 | 12 | 10 | 2 | 0.004 | 0.0003 | 0.001 | 2 | 0.223 | 0.198 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0179 | 0.004 | 12 | 10 | 2 | 0.004 | 0.0003 | 0.001 | 2 | 0.223 | 0.198 |
| `725d165` | 2026-11-10 | 3/3 | 0.0179 | 0.004 | 12 | 10 | 2 | 0.004 | 0.0003 | 0.001 | 2 | 0.223 | 0.198 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0179 | 0.0039 | 12 | 10 | 2 | 0.005 | 0.0004 | 0.001 | 2 | 0.223 | 0.198 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0174 | 0.0039 | 12 | 10 | 2 | 0.004 | 0.0003 | 0.001 | 2 | 0.223 | 0.199 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0174 | 0.0039 | 12 | 10 | 2 | 0.004 | 0.0003 | 0.001 | 2 | 0.223 | 0.198 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0183 | 0.0038 | 12 | 10 | 2 | 0.004 | 0.0003 | 0.001 | 2 | 0.223 | 0.198 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0183 | 0.0038 | 12 | 10 | 2 | 0.004 | 0.0003 | 0.001 | 2 | 0.222 | 0.198 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0183 | 0.0038 | 12 | 10 | 2 | 0.004 | 0.0003 | 0.001 | 2 | 0.223 | 0.198 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0179 | 0.0038 | 12 | 10 | 2 | 0.005 | 0.0004 | 0.001 | 2 | 0.223 | 0.199 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0179 | 0.0038 | 12 | 10 | 2 | 0.005 | 0.0004 | 0.001 | 2 | 0.222 | 0.198 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0182 | 0.004 | 12 | 10 | 2 | 0.006 | 0.0005 | 0.001 | 2 | 0.223 | 0.198 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0178 | 0.0041 | 12 | 10 | 2 | 0.005 | 0.0004 | 0.001 | 2 | 0.222 | 0.198 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0179 | 0.004 | 12 | 10 | 2 | 0.006 | 0.0005 | 0.001 | 2 | 0.222 | 0.197 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0179 | 0.004 | 12 | 10 | 2 | 0.005 | 0.0004 | 0.001 | 2 | 0.224 | 0.2 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0179 | 0.0039 | 12 | 10 | 2 | 0.007 | 0.0006 | 0.001 | 2 | 0.222 | 0.197 |
| `de79529` | 2026-12-20 | 3/3 | 0.0179 | 0.0039 | 12 | 10 | 2 | 0.006 | 0.0005 | 0.001 | 2 | 0.223 | 0.198 |

### `test_ac4_003_perdida_del_acceso_con_sesion_abierta`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-003] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC4: Desactivación de cuentas sin pérdida de historial |
| Descripción del criterio | Al haber un usuario desactivado: no puede iniciar sesión; si lo intenta, ve el mismo mensaje genérico de cualquier error de ingreso (US-01 AC4), para no revelar qué cuentas existen. Si tenía sesión abierta, pierde el acceso en su siguiente acción. La cuenta no se elimina, sus reservas pasadas se conservan sin cambios y siguen apareciendo en el historial de validación y en las sanciones. |
| Descripción del caso de prueba | Pérdida del acceso con sesión abierta (asegurar que quien tenía una sesión abierta al ser desactivado pierde el acceso en su siguiente acción y es dirigido al ingreso) |
| Nota | La página Mis solicitudes (US-09) se mide con el caso, porque el criterio es lo que ve la cuenta antes y después de desactivarla: un cambio de esa página cambia también las métricas de este caso. Si baja su salud sin cambios de US-08, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.042 | 0.0401 | 0.0419 | 0.0418 | 0.0419 | Mediana | 0.043 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 29 | 29 | 29 | 29 | 29 | Mediana | 29 | 100 |
| Lectura | 27 | 27 | 27 | 27 | 27 | Mediana | 27 | 100 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.013 | 0.009 | 0.014 | 0.0135 | 0.014 | Mediana | 0.019 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0005 | 0.000462 | 0.0005 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 8 | 8 | 8 | 8 | ≤2 | Absoluta | 8 | 25 |
| Mem. peak | 0.622 | 0.619 | 0.621 | 0.621 | 0.621 | Mediana | 0.623 | 100 |
| Mem. final | 0.29 | 0.288 | 0.289 | 0.29 | 0.289 | Mediana | 0.292 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.042 | 0 | 29 | 27 | 2 | 0.018 | 0.0006 | 0.001 | 8 | 0.62 | 0.289 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.042 | 0 | 29 | 27 | 2 | 0.016 | 0.0006 | 0.001 | 8 | 0.621 | 0.29 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0415 | 0 | 29 | 27 | 2 | 0.014 | 0.0005 | 0.001 | 8 | 0.62 | 0.289 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0411 | 0 | 29 | 27 | 2 | 0.009 | 0.0003 | 0.001 | 8 | 0.621 | 0.29 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0401 | 0 | 29 | 27 | 2 | 0.009 | 0.0003 | 0.001 | 8 | 0.62 | 0.289 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0419 | 0 | 29 | 27 | 2 | 0.016 | 0.0006 | 0.001 | 8 | 0.622 | 0.291 |
| `725d165` | 2026-11-10 | 3/3 | 0.0401 | 0 | 29 | 27 | 2 | 0.009 | 0.0003 | 0.001 | 8 | 0.62 | 0.289 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0424 | 0 | 29 | 27 | 2 | 0.014 | 0.0005 | 0.001 | 8 | 0.621 | 0.29 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0413 | 0 | 29 | 27 | 2 | 0.01 | 0.0003 | 0.001 | 8 | 0.621 | 0.289 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0413 | 0 | 29 | 27 | 2 | 0.01 | 0.0003 | 0.001 | 8 | 0.621 | 0.289 |
| `63c714a` | 2026-12-10 | 5/5 | 0.043 | 0 | 29 | 27 | 2 | 0.019 | 0.0007 | 0.001 | 8 | 0.62 | 0.289 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0424 | 0 | 29 | 27 | 2 | 0.015 | 0.0005 | 0.001 | 8 | 0.623 | 0.292 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0424 | 0 | 29 | 27 | 2 | 0.013 | 0.0004 | 0.001 | 8 | 0.621 | 0.29 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0418 | 0 | 29 | 27 | 2 | 0.015 | 0.0005 | 0.001 | 8 | 0.622 | 0.291 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0418 | 0 | 29 | 27 | 2 | 0.015 | 0.0005 | 0.001 | 8 | 0.621 | 0.289 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0417 | 0 | 29 | 27 | 2 | 0.012 | 0.0004 | 0.001 | 8 | 0.619 | 0.288 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0419 | 0 | 29 | 27 | 2 | 0.014 | 0.0005 | 0.001 | 8 | 0.62 | 0.289 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0424 | 0 | 29 | 27 | 2 | 0.016 | 0.0006 | 0.001 | 8 | 0.62 | 0.289 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0424 | 0 | 29 | 27 | 2 | 0.014 | 0.0005 | 0.001 | 8 | 0.622 | 0.29 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.042 | 0 | 29 | 27 | 2 | 0.013 | 0.0004 | 0.001 | 8 | 0.623 | 0.291 |
| `de79529` | 2026-12-20 | 3/3 | 0.042 | 0 | 29 | 27 | 2 | 0.013 | 0.0004 | 0.001 | 8 | 0.622 | 0.29 |

### `test_ac4_004_conservacion_de_reservas_e_historial`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | fe9d8f1 (2026-11-23 12:19:10) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-004] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC4: Desactivación de cuentas sin pérdida de historial |
| Descripción del criterio | Al haber un usuario desactivado: no puede iniciar sesión; si lo intenta, ve el mismo mensaje genérico de cualquier error de ingreso (US-01 AC4), para no revelar qué cuentas existen. Si tenía sesión abierta, pierde el acceso en su siguiente acción. La cuenta no se elimina, sus reservas pasadas se conservan sin cambios y siguen apareciendo en el historial de validación y en las sanciones. |
| Descripción del caso de prueba | Conservación de reservas e historial (comprobar que las solicitudes y reservas pasadas de la cuenta desactivada se conservan sin cambios y siguen apareciendo en el historial de validación, las sanciones y los reportes) |
| Nota | El historial de validación (US-11) y las sanciones de la cuenta (US-12, que crecieron en `287be7d`) se miden con el caso, porque el criterio es que sigan visibles tras desactivarla: un cambio de esas páginas cambia también las métricas de este caso. Si baja su salud sin cambios de US-08, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0606 | 0.0606 | 0.0621 | 0.0617 | 0.0621 | Mediana | 0.0625 | 100 |
| Verificación | 0.0031 | 0.0029 | 0.0031 | 0.00305 | 0.0031 | Mediana | 0.0031 | 100 |
| Consultas DB | 36 | 35 | 36 | 35.7 | 36 | Mediana | 36 | 100 |
| Lectura | 34 | 33 | 34 | 33.7 | 34 | Mediana | 34 | 100 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.013 | 0.013 | 0.018 | 0.0182 | 0.018 | Mediana | 0.023 | 100 |
| T. DB prom. | 0.0004 | 0.0004 | 0.0005 | 0.000531 | 0.0005 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 7 | 7 | 7 | 7 | ≤2 | Absoluta | 7 | 38 |
| Mem. peak | 0.601 | 0.597 | 0.6 | 0.6 | 0.6 | Mediana | 0.602 | 100 |
| Mem. final | 0.374 | 0.37 | 0.374 | 0.373 | 0.374 | Mediana | 0.375 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0227 | 0 | 21 | 19 | 2 | 0.007 | 0.0003 | 0.001 | 6 | 0.449 | 0.115 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.024 | 0 | 21 | 19 | 2 | 0.012 | 0.0006 | 0.001 | 6 | 0.449 | 0.115 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0465 | 0.0015 | 29 | 27 | 2 | 0.013 | 0.0004 | 0.002 | 6 | 0.454 | 0.314 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0464 | 0.0014 | 29 | 27 | 2 | 0.013 | 0.0004 | 0.002 | 6 | 0.455 | 0.315 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0453 | 0.0016 | 29 | 27 | 2 | 0.011 | 0.0004 | 0.002 | 6 | 0.458 | 0.318 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0464 | 0.0015 | 29 | 27 | 2 | 0.016 | 0.0006 | 0.002 | 6 | 0.461 | 0.32 |
| `725d165` | 2026-11-10 | 0/2 | 0.0469 | 0.0014 | 29 | 27 | 2 | 0.019 | 0.0007 | 0.002 | 6 | 0.46 | 0.32 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.046 | 0.0015 | 29 | 27 | 2 | 0.013 | 0.0004 | 0.002 | 6 | 0.459 | 0.318 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0618 | 0.003 | 35 | 33 | 2 | 0.023 | 0.0007 | 0.002 | 7 | 0.601 | 0.374 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0614 | 0.003 | 35 | 33 | 2 | 0.018 | 0.0005 | 0.002 | 7 | 0.6 | 0.373 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0621 | 0.0029 | 35 | 33 | 2 | 0.021 | 0.0006 | 0.002 | 7 | 0.6 | 0.374 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.061 | 0.0031 | 35 | 33 | 2 | 0.018 | 0.0005 | 0.002 | 7 | 0.599 | 0.373 |
| `287be7d` | 2026-12-10 | 5/5 | 0.0615 | 0.0031 | 36 | 34 | 2 | 0.019 | 0.0005 | 0.002 | 7 | 0.601 | 0.374 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0622 | 0.0031 | 36 | 34 | 2 | 0.02 | 0.0006 | 0.002 | 7 | 0.602 | 0.375 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0622 | 0.0031 | 36 | 34 | 2 | 0.02 | 0.0006 | 0.002 | 7 | 0.602 | 0.375 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0625 | 0.003 | 36 | 34 | 2 | 0.018 | 0.0005 | 0.002 | 7 | 0.598 | 0.371 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0621 | 0.0031 | 36 | 34 | 2 | 0.017 | 0.0005 | 0.002 | 7 | 0.599 | 0.372 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0621 | 0.003 | 36 | 34 | 2 | 0.017 | 0.0005 | 0.002 | 7 | 0.597 | 0.37 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0621 | 0.003 | 36 | 34 | 2 | 0.02 | 0.0006 | 0.002 | 7 | 0.598 | 0.371 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0606 | 0.0031 | 36 | 34 | 2 | 0.013 | 0.0004 | 0.002 | 7 | 0.601 | 0.374 |
| `de79529` | 2026-12-20 | 3/3 | 0.0606 | 0.0031 | 36 | 34 | 2 | 0.013 | 0.0004 | 0.002 | 7 | 0.601 | 0.374 |

### `test_ac4_005_imposibilidad_de_eliminar_una_cuenta`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-005] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC4: Desactivación de cuentas sin pérdida de historial |
| Descripción del criterio | Al haber un usuario desactivado: no puede iniciar sesión; si lo intenta, ve el mismo mensaje genérico de cualquier error de ingreso (US-01 AC4), para no revelar qué cuentas existen. Si tenía sesión abierta, pierde el acceso en su siguiente acción. La cuenta no se elimina, sus reservas pasadas se conservan sin cambios y siguen apareciendo en el historial de validación y en las sanciones. |
| Descripción del caso de prueba | Imposibilidad de eliminar una cuenta (garantizar que una cuenta no puede borrarse desde el panel ni desde la administración de Django) |
| Nota | Costo explicado: `consultas_lectura` +1 en `fe9d8f1`, porque `es_administrador` pasó a consultar el rol (regla del primer administrador de esta historia). Es un costo de US-08 y no lleva ajuste. Si el caso abre el historial de validación, una de las dos lecturas de ese historial es evitable (Observación QA de US-07 AC3-001). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0214 | 0.0199 | 0.0208 | 0.0209 | 0.0208 | Mediana | 0.0218 | 100 |
| Verificación | 0.0009 | 0.0008 | 0.0009 | 0.00089 | 0.0009 | Mediana | 0.0009 | 100 |
| Consultas DB | 12 | 11 | 12 | 11.6 | 12 | Mediana | 12 | 100 |
| Lectura | 12 | 11 | 12 | 11.6 | 12 | Mediana | 12 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.004 | 0.003 | 0.004 | 0.0039 | 0.004 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0003 | 0.000329 | 0.0003 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.615 | 0.612 | 0.616 | 0.615 | 0.616 | Mediana | 0.618 | 100 |
| Mem. final | 0.561 | 0.558 | 0.561 | 0.561 | 0.561 | Mediana | 0.564 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0203 | 0.0009 | 11 | 11 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.612 | 0.558 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0203 | 0.0008 | 11 | 11 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.612 | 0.559 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0204 | 0.0009 | 11 | 11 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.612 | 0.559 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0203 | 0.0008 | 11 | 11 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.612 | 0.559 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0199 | 0.0009 | 11 | 11 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.613 | 0.56 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0199 | 0.0009 | 11 | 11 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.613 | 0.56 |
| `725d165` | 2026-11-10 | 3/3 | 0.0199 | 0.0009 | 11 | 11 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.613 | 0.559 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0204 | 0.0009 | 11 | 11 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.614 | 0.561 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0215 | 0.0009 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.618 | 0.564 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0208 | 0.0009 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.617 | 0.563 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0218 | 0.0009 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.618 | 0.563 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0218 | 0.0009 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.617 | 0.563 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0218 | 0.0009 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.617 | 0.562 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0207 | 0.0009 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.618 | 0.563 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0207 | 0.0009 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.616 | 0.562 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0214 | 0.0009 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.616 | 0.561 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0213 | 0.0009 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.616 | 0.562 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0213 | 0.0009 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.617 | 0.562 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0213 | 0.0009 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.617 | 0.562 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0214 | 0.0009 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.616 | 0.561 |
| `de79529` | 2026-12-20 | 3/3 | 0.0214 | 0.0009 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.615 | 0.561 |

### `test_ac4_006_reactivacion_tras_intentos_con_la_cuenta_desactivada`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC4-006] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC4: Desactivación de cuentas sin pérdida de historial |
| Descripción del criterio | Al haber un usuario desactivado: no puede iniciar sesión; si lo intenta, ve el mismo mensaje genérico de cualquier error de ingreso (US-01 AC4), para no revelar qué cuentas existen. Si tenía sesión abierta, pierde el acceso en su siguiente acción. La cuenta no se elimina, sus reservas pasadas se conservan sin cambios y siguen apareciendo en el historial de validación y en las sanciones. |
| Descripción del caso de prueba | Reactivación tras intentos de ingreso con la cuenta desactivada (garantizar que una cuenta reactivada entra con su contraseña aunque haya acumulado intentos de ingreso mientras estaba desactivada) |
| Nota | Los intentos de ingreso de una cuenta desactivada se cuentan igual que los de una activa (US-01 AC4-007), así que pueden dejarla bloqueada. El oráculo no depende de cuál corrección se elija en ADR-G-17: con las dos, la cuenta reactivada entra.<br><br>Depende de ADR-G-17: la decisión elige cuál de las dos correcciones se aplica; el oráculo del caso no cambia. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0197 | - | - | - | - | - | - | 0 |
| Verificación | 0.0004 | - | - | - | - | - | - | 0 |
| Consultas DB | 19 | - | - | - | - | - | - | 0 |
| Lectura | 17 | - | - | - | - | - | - | 0 |
| Escritura | 2 | - | - | - | - | - | - | 0 |
| T. DB total | 0.008 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.0004 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.001 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 6 | - | - | - | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 0.383 | - | - | - | - | - | - | 0 |
| Mem. final | 0.0684 | - | - | - | - | - | - | 0 |

```text
AssertionError: La cuenta reactivada no entra: conserva el bloqueo acumulado mientras estaba desactivada
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Defecto real en `main` (`d9c19fc`): tras 5 intentos de ingreso con la clave correcta mientras la cuenta está desactivada, el panel la reactiva con el aviso "Reactivaste la cuenta de Rosa Prueba. Puede volver a entrar con su contraseña.", pero la puerta responde `200` con el error genérico hasta que vence el bloqueo.<br>Causa: `services.cambiar_estado_de_cuenta` (`personas/services.py`) solo cambia `is_active`; los intentos de una cuenta desactivada se cuentan igual (US-01 AC4-007) y fijan `bloqueado_hasta`, que la reactivación no limpia.<br>Corrección: depende de ADR-G-17. O se ponen en 0 `intentos_fallidos` y `bloqueado_hasta` al reactivar, o la puerta deja de contar los intentos de una cuenta desactivada. Con cualquiera de las dos, este caso pasa.<br>Impacto: el bloqueo vence solo a los 15 minutos (ADR-G-16) y no abre ningún acceso, pero el aviso del panel es falso durante ese plazo. |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0209 | 0.0004 | 20 | 18 | 2 | 0.005 | 0.0003 | 0.001 | 6 | 0.382 | 0.0692 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0209 | 0.0004 | 20 | 18 | 2 | 0.004 | 0.0002 | 0.001 | 6 | 0.384 | 0.0705 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0208 | 0.0004 | 20 | 18 | 2 | 0.005 | 0.0003 | 0.001 | 6 | 0.383 | 0.0703 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.021 | 0.0005 | 20 | 18 | 2 | 0.007 | 0.0003 | 0.001 | 6 | 0.383 | 0.0702 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0206 | 0.0004 | 20 | 18 | 2 | 0.006 | 0.0003 | 0.001 | 6 | 0.384 | 0.0702 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0213 | 0.0004 | 20 | 18 | 2 | 0.008 | 0.0004 | 0.001 | 6 | 0.384 | 0.0704 |
| `725d165` | 2026-11-10 | 0/2 | 0.0207 | 0.0004 | 20 | 18 | 2 | 0.006 | 0.0003 | 0.001 | 6 | 0.383 | 0.0698 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0204 | 0.0004 | 20 | 18 | 2 | 0.01 | 0.0005 | 0.001 | 6 | 0.384 | 0.0703 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0207 | 0.0005 | 20 | 18 | 2 | 0.007 | 0.0003 | 0.001 | 6 | 0.384 | 0.0698 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0205 | 0.0005 | 20 | 18 | 2 | 0.005 | 0.0003 | 0.001 | 6 | 0.383 | 0.0706 |
| `63c714a` | 2026-12-10 | 0/5 | 0.021 | 0.0004 | 20 | 18 | 2 | 0.005 | 0.0003 | 0.001 | 6 | 0.384 | 0.0703 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0201 | 0.0004 | 20 | 18 | 2 | 0.006 | 0.0003 | 0.001 | 6 | 0.383 | 0.0701 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0203 | 0.0004 | 20 | 18 | 2 | 0.007 | 0.0003 | 0.001 | 6 | 0.384 | 0.0698 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0206 | 0.0004 | 20 | 18 | 2 | 0.004 | 0.0002 | 0.001 | 6 | 0.384 | 0.0705 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0217 | 0.0005 | 20 | 18 | 2 | 0.009 | 0.0005 | 0.001 | 6 | 0.383 | 0.0699 |
| `7770bef` | 2026-12-15 | 0/5 | 0.021 | 0.0004 | 20 | 18 | 2 | 0.006 | 0.0003 | 0.001 | 6 | 0.384 | 0.0699 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0208 | 0.0005 | 20 | 18 | 2 | 0.008 | 0.0004 | 0.001 | 6 | 0.384 | 0.0698 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.02 | 0.0005 | 19 | 17 | 2 | 0.004 | 0.0002 | 0.001 | 6 | 0.383 | 0.0684 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.0194 | 0.0004 | 19 | 17 | 2 | 0.004 | 0.0002 | 0.001 | 6 | 0.383 | 0.0682 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0198 | 0.0004 | 19 | 17 | 2 | 0.008 | 0.0004 | 0.001 | 6 | 0.384 | 0.0692 |
| `de79529` | 2026-12-20 | 0/2 | 0.0197 | 0.0004 | 19 | 17 | 2 | 0.008 | 0.0004 | 0.001 | 6 | 0.383 | 0.0684 |

### `test_ac5_001_acceso_a_las_pantallas_de_cada_rol`

| Campo | Valor |
| --- | --- |
| Salud | 87/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | fe9d8f1 (2026-11-23 12:19:10) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-001] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC5: Acceso a pantallas según el rol |
| Descripción del criterio | Cada usuario tiene acceso solamente a las pantallas que le corresponden según su rol (o roles). Cada rol tiene su propia puerta de ingreso: una cuenta solo entra por la puerta de un rol que tiene y, si tiene varios, llega al panel de la puerta por la que entró. En la raíz `/`, una cuenta con varios roles va al panel del primero de sus roles en este orden de prioridad: administrador, validador, personal de apoyo y solicitante. El administrador también accede al historial de validación. |
| Descripción del caso de prueba | Acceso a las pantallas de cada rol (confirmar que cada rol accede a las suyas: el solicitante al asistente y sus solicitudes, el validador al panel de validación, el personal de apoyo a sus bloques y el administrador al panel de administración) |
| Nota | Las pantallas son la acción que se prueba y no se pueden llevar a Verificación: lo que cambien en otras historias (`/solicitar/`, `/validador/`, `/configuracion/bloques/`) entra en la salud de este caso.<br><br>Ajuste de salud: El caso abre pantallas de otras historias (`/solicitar/` de US-02, `/validador/` de US-07 o la jornada de bloques), porque el criterio es el acceso a ellas. De la revisión del horario en cada paso del asistente de US-02 (`d7a12ff`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +4, `consultas_lectura` +4, `memoria_peak_mb` +246 KB, `memoria_final_mb` +102 KB, que no son de US-08. Las etiquetas `consultas_db:sum_70`, `consultas_lectura:sum_70`, `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_80` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +2 en `fe9d8f1`, porque `es_administrador` pasó a consultar el rol (regla del primer administrador de esta historia). Es un costo de US-08 y no lleva ajuste. Si el caso abre el historial de validación, una de las dos lecturas de ese historial es evitable (Observación QA de US-07 AC3-001). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.161 | 0.15 | 0.153 | 0.156 | 0.153 | Mediana | 0.161 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 86 | 81 | 81 | 82.8 | 81 | Mediana | 86 | 88 |
| Lectura | 84 | 79 | 79 | 80.8 | 79 | Mediana | 84 | 87 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.055 | 0.034 | 0.047 | 0.0483 | 0.047 | Mediana | 0.055 | 100 |
| T. DB prom. | 0.0006 | 0.0004 | 0.0006 | 0.000585 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 9 | 8 | 8 | 8.15 | ≤2 | Absoluta | 9 | 13 |
| Mem. peak | 1.58 | 1.33 | 1.33 | 1.44 | 1.33 | Mediana | 1.58 | 27 |
| Mem. final | 1.35 | 1.25 | 1.25 | 1.29 | 1.25 | Mediana | 1.35 | 69 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.137 | 0.0005 | 74 | 72 | 2 | 0.044 | 0.0006 | 0.002 | 6 | 1.2 | 1.13 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.14 | 0.0005 | 74 | 72 | 2 | 0.041 | 0.0006 | 0.002 | 6 | 1.2 | 1.13 |
| `561bba1` | 2026-11-09 | 0/5 | 0.14 | 0.0005 | 74 | 72 | 2 | 0.046 | 0.0006 | 0.002 | 6 | 1.2 | 1.13 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.143 | 0.0005 | 75 | 73 | 2 | 0.043 | 0.0006 | 0.002 | 6 | 1.21 | 1.14 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.142 | 0.0005 | 75 | 73 | 2 | 0.046 | 0.0006 | 0.002 | 6 | 1.21 | 1.13 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.144 | 0.0005 | 75 | 73 | 2 | 0.041 | 0.0005 | 0.002 | 6 | 1.21 | 1.14 |
| `725d165` | 2026-11-10 | 0/2 | 0.143 | 0.0005 | 75 | 73 | 2 | 0.055 | 0.0007 | 0.002 | 6 | 1.21 | 1.14 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.139 | 0.0005 | 75 | 73 | 2 | 0.042 | 0.0006 | 0.002 | 6 | 1.21 | 1.14 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.153 | 0 | 81 | 79 | 2 | 0.046 | 0.0006 | 0.002 | 8 | 1.33 | 1.25 |
| `50acfac` | 2026-11-23 | 3/3 | 0.153 | 0 | 81 | 79 | 2 | 0.046 | 0.0006 | 0.002 | 8 | 1.33 | 1.25 |
| `63c714a` | 2026-12-10 | 5/5 | 0.153 | 0 | 81 | 79 | 2 | 0.05 | 0.0006 | 0.002 | 8 | 1.33 | 1.25 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.153 | 0 | 81 | 79 | 2 | 0.054 | 0.0007 | 0.002 | 8 | 1.33 | 1.25 |
| `287be7d` | 2026-12-10 | 5/5 | 0.15 | 0 | 81 | 79 | 2 | 0.043 | 0.0005 | 0.002 | 8 | 1.33 | 1.25 |
| `69c938b` | 2026-12-15 | 5/5 | 0.151 | 0 | 81 | 79 | 2 | 0.047 | 0.0006 | 0.002 | 8 | 1.33 | 1.25 |
| `eed76db` | 2026-12-15 | 3/3 | 0.151 | 0 | 81 | 79 | 2 | 0.047 | 0.0006 | 0.002 | 8 | 1.33 | 1.25 |
| `7770bef` | 2026-12-15 | 5/5 | 0.159 | 0 | 84 | 82 | 2 | 0.045 | 0.0005 | 0.002 | 8 | 1.56 | 1.34 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.16 | 0 | 84 | 82 | 2 | 0.034 | 0.0004 | 0.002 | 8 | 1.56 | 1.34 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.161 | 0 | 84 | 82 | 2 | 0.055 | 0.0007 | 0.002 | 8 | 1.56 | 1.34 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.159 | 0 | 85 | 83 | 2 | 0.051 | 0.0006 | 0.002 | 8 | 1.56 | 1.34 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.161 | 0 | 86 | 84 | 2 | 0.055 | 0.0006 | 0.002 | 9 | 1.58 | 1.35 |
| `de79529` | 2026-12-20 | 3/3 | 0.161 | 0 | 86 | 84 | 2 | 0.055 | 0.0006 | 0.002 | 9 | 1.58 | 1.35 |

### `test_ac5_002_bloqueo_de_pantallas_ajenas`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-002] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC5: Acceso a pantallas según el rol |
| Descripción del criterio | Cada usuario tiene acceso solamente a las pantallas que le corresponden según su rol (o roles). Cada rol tiene su propia puerta de ingreso: una cuenta solo entra por la puerta de un rol que tiene y, si tiene varios, llega al panel de la puerta por la que entró. En la raíz `/`, una cuenta con varios roles va al panel del primero de sus roles en este orden de prioridad: administrador, validador, personal de apoyo y solicitante. El administrador también accede al historial de validación. |
| Descripción del caso de prueba | Bloqueo de pantallas ajenas al rol (verificar que un usuario autenticado no accede a las pantallas de un rol que no tiene, aun escribiendo la dirección, y es redirigido sin ver datos) |
| Nota | El administrador también entra al historial de validación (decisión del 04/10: el administrador valida), por eso esa pantalla no se cuenta como ajena para él.<br><br>Costo explicado: `consultas_lectura` +4 en `fe9d8f1`, porque `es_administrador` pasó a consultar el rol (regla del primer administrador de esta historia). Es un costo de US-08 y no lleva ajuste. Si el caso abre el historial de validación, una de las dos lecturas de ese historial es evitable (Observación QA de US-07 AC3-001). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0755 | 0.0718 | 0.0747 | 0.0746 | 0.0747 | Mediana | 0.0763 | 100 |
| Verificación | 0.0001 | 0.0001 | 0.0001 | 0.0001 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 71 | 69 | 71 | 70.2 | 71 | Mediana | 71 | 100 |
| Lectura | 71 | 69 | 71 | 70.2 | 71 | Mediana | 71 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.021 | 0.003 | 0.023 | 0.0217 | 0.023 | Mediana | 0.031 | 100 |
| T. DB prom. | 0.0003 | 0 | 0.0003 | 0.000314 | 0.0003 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.439 | 0.433 | 0.44 | 0.439 | 0.44 | Mediana | 0.442 | 100 |
| Mem. final | 0.39 | 0.385 | 0.391 | 0.39 | 0.391 | Mediana | 0.393 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0736 | 0.0001 | 69 | 69 | 0 | 0.028 | 0.0004 | 0.001 | 0 | 0.433 | 0.385 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0736 | 0.0001 | 69 | 69 | 0 | 0.028 | 0.0004 | 0.001 | 0 | 0.435 | 0.387 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0743 | 0.0001 | 69 | 69 | 0 | 0.021 | 0.0003 | 0.001 | 0 | 0.434 | 0.387 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0723 | 0.0001 | 69 | 69 | 0 | 0.005 | 0.0001 | 0.001 | 0 | 0.436 | 0.388 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0736 | 0.0001 | 69 | 69 | 0 | 0.018 | 0.0003 | 0.001 | 0 | 0.439 | 0.391 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.074 | 0.0001 | 69 | 69 | 0 | 0.028 | 0.0004 | 0.001 | 0 | 0.438 | 0.39 |
| `725d165` | 2026-11-10 | 3/3 | 0.074 | 0.0001 | 69 | 69 | 0 | 0.024 | 0.0003 | 0.001 | 0 | 0.439 | 0.391 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0718 | 0.0001 | 69 | 69 | 0 | 0.003 | 0 | 0.001 | 0 | 0.438 | 0.389 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0763 | 0.0001 | 71 | 71 | 0 | 0.019 | 0.0003 | 0.001 | 0 | 0.442 | 0.392 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0759 | 0.0001 | 71 | 71 | 0 | 0.019 | 0.0003 | 0.001 | 0 | 0.44 | 0.391 |
| `63c714a` | 2026-12-10 | 5/5 | 0.075 | 0.0001 | 71 | 71 | 0 | 0.024 | 0.0003 | 0.001 | 0 | 0.44 | 0.391 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0754 | 0.0001 | 71 | 71 | 0 | 0.019 | 0.0003 | 0.001 | 0 | 0.441 | 0.391 |
| `287be7d` | 2026-12-10 | 3/3 | 0.075 | 0.0001 | 71 | 71 | 0 | 0.018 | 0.0003 | 0.001 | 0 | 0.441 | 0.392 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0747 | 0.0001 | 71 | 71 | 0 | 0.027 | 0.0004 | 0.001 | 0 | 0.441 | 0.391 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0747 | 0.0001 | 71 | 71 | 0 | 0.027 | 0.0004 | 0.001 | 0 | 0.441 | 0.391 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0746 | 0.0001 | 71 | 71 | 0 | 0.026 | 0.0004 | 0.001 | 0 | 0.441 | 0.392 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0752 | 0.0001 | 71 | 71 | 0 | 0.023 | 0.0003 | 0.001 | 0 | 0.442 | 0.393 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0749 | 0.0001 | 71 | 71 | 0 | 0.026 | 0.0004 | 0.001 | 0 | 0.441 | 0.392 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0759 | 0.0001 | 71 | 71 | 0 | 0.031 | 0.0004 | 0.001 | 0 | 0.442 | 0.393 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0755 | 0.0001 | 71 | 71 | 0 | 0.021 | 0.0003 | 0.001 | 0 | 0.441 | 0.391 |
| `de79529` | 2026-12-20 | 3/3 | 0.0755 | 0.0001 | 71 | 71 | 0 | 0.021 | 0.0003 | 0.001 | 0 | 0.439 | 0.39 |

### `test_ac5_003_usuario_con_varios_roles`

| Campo | Valor |
| --- | --- |
| Salud | 87/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-003] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC5: Acceso a pantallas según el rol |
| Descripción del criterio | Cada usuario tiene acceso solamente a las pantallas que le corresponden según su rol (o roles). Cada rol tiene su propia puerta de ingreso: una cuenta solo entra por la puerta de un rol que tiene y, si tiene varios, llega al panel de la puerta por la que entró. En la raíz `/`, una cuenta con varios roles va al panel del primero de sus roles en este orden de prioridad: administrador, validador, personal de apoyo y solicitante. El administrador también accede al historial de validación. |
| Descripción del caso de prueba | Usuario con varios roles (asegurar que quien tiene más de un rol accede a las pantallas de todos ellos y a ninguna otra) |
| Nota | Las pantallas son la acción que se prueba y no se pueden llevar a Verificación: lo que cambien en otras historias entra en la salud de este caso.<br><br>Ajuste de salud: El caso abre pantallas de otras historias (`/solicitar/` de US-02, `/validador/` de US-07 o la jornada de bloques), porque el criterio es el acceso a ellas. De la revisión del horario en cada paso del asistente de US-02 (`d7a12ff`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +3, `consultas_lectura` +3, `memoria_peak_mb` +169 KB, `memoria_final_mb` +24 KB, que no son de US-08. Las etiquetas `consultas_db:sum_60`, `consultas_lectura:sum_60`, `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +2 en `fe9d8f1`, porque `es_administrador` pasó a consultar el rol (regla del primer administrador de esta historia). Es un costo de US-08 y no lleva ajuste. Si el caso abre el historial de validación, una de las dos lecturas de ese historial es evitable (Observación QA de US-07 AC3-001). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.103 | 0.0927 | 0.0954 | 0.0971 | 0.0954 | Mediana | 0.103 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 63 | 56 | 59 | 58.9 | 59 | Mediana | 63 | 86 |
| Lectura | 61 | 54 | 57 | 56.9 | 57 | Mediana | 61 | 86 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.038 | 0.025 | 0.033 | 0.0331 | 0.033 | Mediana | 0.039 | 100 |
| T. DB prom. | 0.0006 | 0.0004 | 0.0006 | 0.000548 | 0.0006 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 7 | 5 | 6 | 5.71 | ≤2 | Absoluta | 7 | 38 |
| Mem. peak | 0.997 | 0.808 | 0.818 | 0.865 | 0.818 | Mediana | 0.997 | 16 |
| Mem. final | 0.774 | 0.731 | 0.741 | 0.748 | 0.741 | Mediana | 0.774 | 86 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0927 | 0 | 56 | 54 | 2 | 0.033 | 0.0006 | 0.002 | 5 | 0.808 | 0.731 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0939 | 0 | 56 | 54 | 2 | 0.034 | 0.0006 | 0.002 | 5 | 0.812 | 0.735 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0945 | 0 | 56 | 54 | 2 | 0.025 | 0.0004 | 0.002 | 5 | 0.811 | 0.734 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0968 | 0 | 57 | 55 | 2 | 0.036 | 0.0006 | 0.002 | 5 | 0.814 | 0.737 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0952 | 0 | 57 | 55 | 2 | 0.029 | 0.0005 | 0.002 | 5 | 0.814 | 0.739 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0954 | 0 | 57 | 55 | 2 | 0.031 | 0.0005 | 0.002 | 5 | 0.818 | 0.743 |
| `725d165` | 2026-11-10 | 3/3 | 0.0954 | 0 | 57 | 55 | 2 | 0.031 | 0.0005 | 0.002 | 5 | 0.817 | 0.741 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0935 | 0 | 57 | 55 | 2 | 0.031 | 0.0005 | 0.002 | 5 | 0.818 | 0.742 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0952 | 0 | 59 | 57 | 2 | 0.031 | 0.0005 | 0.002 | 6 | 0.818 | 0.742 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0952 | 0 | 59 | 57 | 2 | 0.031 | 0.0005 | 0.002 | 6 | 0.817 | 0.741 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0963 | 0 | 59 | 57 | 2 | 0.033 | 0.0006 | 0.002 | 6 | 0.816 | 0.74 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0961 | 0 | 59 | 57 | 2 | 0.034 | 0.0006 | 0.002 | 6 | 0.817 | 0.741 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0961 | 0 | 59 | 57 | 2 | 0.034 | 0.0006 | 0.002 | 6 | 0.817 | 0.741 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0952 | 0 | 59 | 57 | 2 | 0.032 | 0.0005 | 0.002 | 6 | 0.818 | 0.741 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0952 | 0 | 59 | 57 | 2 | 0.031 | 0.0005 | 0.002 | 6 | 0.818 | 0.742 |
| `7770bef` | 2026-12-15 | 5/5 | 0.102 | 0 | 61 | 59 | 2 | 0.038 | 0.0006 | 0.002 | 6 | 0.987 | 0.766 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.101 | 0 | 61 | 59 | 2 | 0.037 | 0.0006 | 0.002 | 6 | 0.987 | 0.767 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.102 | 0 | 61 | 59 | 2 | 0.029 | 0.0005 | 0.002 | 6 | 0.986 | 0.766 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.103 | 0 | 62 | 60 | 2 | 0.039 | 0.0006 | 0.002 | 6 | 0.991 | 0.771 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.103 | 0 | 63 | 61 | 2 | 0.038 | 0.0006 | 0.002 | 7 | 0.995 | 0.773 |
| `de79529` | 2026-12-20 | 3/3 | 0.103 | 0 | 63 | 61 | 2 | 0.038 | 0.0006 | 0.002 | 7 | 0.997 | 0.774 |

### `test_ac5_004_acciones_protegidas_por_rol`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-004] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC5: Acceso a pantallas según el rol |
| Descripción del criterio | Cada usuario tiene acceso solamente a las pantallas que le corresponden según su rol (o roles). Cada rol tiene su propia puerta de ingreso: una cuenta solo entra por la puerta de un rol que tiene y, si tiene varios, llega al panel de la puerta por la que entró. En la raíz `/`, una cuenta con varios roles va al panel del primero de sus roles en este orden de prioridad: administrador, validador, personal de apoyo y solicitante. El administrador también accede al historial de validación. |
| Descripción del caso de prueba | Acciones protegidas por rol (impedir que un usuario sin el rol correspondiente ejecute acciones por envío directo, como aprobar una solicitud, registrar un check-out o cambiar parámetros) |
| Nota | El check-out usa un código que no existe: el personal de apoyo con ese mismo código recibe `404`, así que el `302` del solicitante viene de la revisión del rol y no del código.<br><br>Costo explicado: `consultas_lectura` +2 en `fe9d8f1`, porque `es_administrador` pasó a consultar el rol (regla del primer administrador de esta historia). Es un costo de US-08 y no lleva ajuste. Si el caso abre el historial de validación, una de las dos lecturas de ese historial es evitable (Observación QA de US-07 AC3-001). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0175 | 0.0159 | 0.0173 | 0.017 | 0.0173 | Mediana | 0.018 | 100 |
| Verificación | 0.0018 | 0.0017 | 0.0019 | 0.00189 | 0.0019 | Mediana | 0.0021 | 100 |
| Consultas DB | 14 | 12 | 14 | 13.2 | 14 | Mediana | 14 | 100 |
| Lectura | 14 | 12 | 14 | 13.2 | 14 | Mediana | 14 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.005 | 0.002 | 0.005 | 0.00471 | 0.005 | Mediana | 0.007 | 100 |
| T. DB prom. | 0.0004 | 0.0001 | 0.0004 | 0.000362 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.187 | 0.183 | 0.187 | 0.186 | 0.187 | Mediana | 0.188 | 100 |
| Mem. final | 0.146 | 0.143 | 0.145 | 0.145 | 0.145 | Mediana | 0.146 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0159 | 0.0019 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.183 | 0.143 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0159 | 0.0019 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.184 | 0.144 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0164 | 0.0021 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.185 | 0.144 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.016 | 0.002 | 12 | 12 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.185 | 0.145 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.016 | 0.0019 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.184 | 0.145 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0159 | 0.0019 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.186 | 0.146 |
| `725d165` | 2026-11-10 | 3/3 | 0.0159 | 0.0019 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.184 | 0.144 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0159 | 0.0019 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.184 | 0.144 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.018 | 0.0019 | 14 | 14 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.186 | 0.145 |
| `50acfac` | 2026-11-23 | 3/3 | 0.018 | 0.0018 | 14 | 14 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.187 | 0.146 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0173 | 0.0019 | 14 | 14 | 0 | 0.002 | 0.0001 | 0.001 | 0 | 0.187 | 0.145 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.018 | 0.0019 | 14 | 14 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.187 | 0.146 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0175 | 0.0019 | 14 | 14 | 0 | 0.002 | 0.0001 | 0.001 | 0 | 0.187 | 0.146 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0171 | 0.0019 | 14 | 14 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.187 | 0.145 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0171 | 0.0019 | 14 | 14 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.187 | 0.145 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0175 | 0.0019 | 14 | 14 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.187 | 0.146 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0176 | 0.0019 | 14 | 14 | 0 | 0.006 | 0.0004 | 0.001 | 0 | 0.187 | 0.145 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0178 | 0.0019 | 14 | 14 | 0 | 0.006 | 0.0004 | 0.001 | 0 | 0.188 | 0.146 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0177 | 0.0017 | 14 | 14 | 0 | 0.006 | 0.0004 | 0.001 | 0 | 0.188 | 0.146 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0175 | 0.0018 | 14 | 14 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.187 | 0.145 |
| `de79529` | 2026-12-20 | 3/3 | 0.0175 | 0.0018 | 14 | 14 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.187 | 0.146 |

### `test_ac5_005_ingreso_por_la_puerta_de_otro_rol`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-005] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC5: Acceso a pantallas según el rol |
| Descripción del criterio | Cada usuario tiene acceso solamente a las pantallas que le corresponden según su rol (o roles). Cada rol tiene su propia puerta de ingreso: una cuenta solo entra por la puerta de un rol que tiene y, si tiene varios, llega al panel de la puerta por la que entró. En la raíz `/`, una cuenta con varios roles va al panel del primero de sus roles en este orden de prioridad: administrador, validador, personal de apoyo y solicitante. El administrador también accede al historial de validación. |
| Descripción del caso de prueba | Ingreso por la puerta de un rol que no se tiene (comprobar que una cuenta no puede iniciar sesión por la puerta de un rol que no posee) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0178 | 0.0178 | 0.0206 | 0.0202 | 0.0206 | Mediana | 0.0212 | 100 |
| Verificación | 0.0032 | 0.003 | 0.0031 | 0.00312 | 0.0031 | Mediana | 0.0032 | 100 |
| Consultas DB | 10 | 10 | 13 | 12.4 | 10 | Mín. especial | 13 | 100 |
| Lectura | 9 | 9 | 12 | 11.4 | 9 | Mín. especial | 12 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.004 | 0.004 | 0.005 | 0.00505 | 0.005 | Mediana | 0.008 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0004 | 0.000414 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.234 | 0.233 | 0.246 | 0.243 | 0.233 | Mín. especial | 0.246 | 100 |
| Mem. final | 0.201 | 0.2 | 0.21 | 0.208 | 0.2 | Mín. especial | 0.211 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0208 | 0.0031 | 13 | 12 | 1 | 0.008 | 0.0006 | 0.001 | 0 | 0.245 | 0.21 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0208 | 0.0031 | 13 | 12 | 1 | 0.007 | 0.0005 | 0.001 | 0 | 0.246 | 0.211 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0212 | 0.0032 | 13 | 12 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.245 | 0.209 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0211 | 0.003 | 13 | 12 | 1 | 0.006 | 0.0005 | 0.001 | 0 | 0.246 | 0.21 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0206 | 0.0032 | 13 | 12 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.246 | 0.211 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0206 | 0.0032 | 13 | 12 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.246 | 0.21 |
| `725d165` | 2026-11-10 | 3/3 | 0.0206 | 0.0032 | 13 | 12 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.245 | 0.21 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0208 | 0.0031 | 13 | 12 | 1 | 0.004 | 0.0003 | 0.001 | 0 | 0.246 | 0.21 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0211 | 0.0031 | 13 | 12 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.246 | 0.21 |
| `50acfac` | 2026-11-23 | 3/3 | 0.021 | 0.0031 | 13 | 12 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.246 | 0.21 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0206 | 0.0031 | 13 | 12 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.245 | 0.21 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0206 | 0.0031 | 13 | 12 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.245 | 0.21 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0206 | 0.0031 | 13 | 12 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.246 | 0.21 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0207 | 0.003 | 13 | 12 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.246 | 0.211 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0207 | 0.003 | 13 | 12 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.246 | 0.21 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0205 | 0.0031 | 13 | 12 | 1 | 0.006 | 0.0005 | 0.001 | 0 | 0.246 | 0.211 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0207 | 0.0031 | 13 | 12 | 1 | 0.004 | 0.0003 | 0.001 | 0 | 0.246 | 0.21 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0181 | 0.0032 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 0 | 0.233 | 0.2 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0181 | 0.0032 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 0 | 0.233 | 0.2 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0179 | 0.0032 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 0 | 0.234 | 0.2 |
| `de79529` | 2026-12-20 | 3/3 | 0.0178 | 0.0032 | 10 | 9 | 1 | 0.004 | 0.0004 | 0.001 | 0 | 0.234 | 0.201 |

### `test_ac5_006_cuenta_tecnica_sin_rol`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | fe9d8f1 (2026-11-23 12:19:10) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-006] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC5: Acceso a pantallas según el rol |
| Descripción del criterio | Cada usuario tiene acceso solamente a las pantallas que le corresponden según su rol (o roles). Cada rol tiene su propia puerta de ingreso: una cuenta solo entra por la puerta de un rol que tiene y, si tiene varios, llega al panel de la puerta por la que entró. En la raíz `/`, una cuenta con varios roles va al panel del primero de sus roles en este orden de prioridad: administrador, validador, personal de apoyo y solicitante. El administrador también accede al historial de validación. |
| Descripción del caso de prueba | Cuenta técnica sin rol (verificar que una cuenta de soporte sin roles accede solo a la administración de Django y a ninguna pantalla de rol) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0357 | 0.0348 | 0.0357 | 0.0357 | 0.0357 | Mediana | 0.0366 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 17 | 17 | 17 | 17 | 17 | Mediana | 17 | 100 |
| Lectura | 17 | 17 | 17 | 17 | 17 | Mediana | 17 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.008 | 0.005 | 0.008 | 0.00754 | 0.008 | Mediana | 0.01 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000454 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.626 | 0.624 | 0.625 | 0.625 | 0.625 | Mediana | 0.626 | 100 |
| Mem. final | 0.583 | 0.581 | 0.582 | 0.582 | 0.582 | Mediana | 0.583 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0537 | 0.0004 | 19 | 19 | 0 | 0.011 | 0.0006 | 0.001 | 0 | 0.871 | 0.72 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0543 | 0.0004 | 19 | 19 | 0 | 0.01 | 0.0005 | 0.001 | 0 | 0.874 | 0.722 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0539 | 0.0004 | 19 | 19 | 0 | 0.008 | 0.0004 | 0.001 | 0 | 0.873 | 0.722 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.055 | 0.0004 | 19 | 19 | 0 | 0.011 | 0.0006 | 0.001 | 0 | 0.874 | 0.723 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0556 | 0.0005 | 19 | 19 | 0 | 0.01 | 0.0005 | 0.001 | 0 | 0.874 | 0.723 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0559 | 0.0005 | 19 | 19 | 0 | 0.01 | 0.0005 | 0.001 | 0 | 0.878 | 0.725 |
| `725d165` | 2026-11-10 | 0/2 | 0.0541 | 0.0004 | 19 | 19 | 0 | 0.012 | 0.0006 | 0.001 | 0 | 0.876 | 0.723 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0541 | 0.0004 | 19 | 19 | 0 | 0.012 | 0.0006 | 0.001 | 0 | 0.877 | 0.725 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0356 | 0 | 17 | 17 | 0 | 0.01 | 0.0006 | 0.001 | 0 | 0.625 | 0.582 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0356 | 0 | 17 | 17 | 0 | 0.009 | 0.0005 | 0.001 | 0 | 0.625 | 0.582 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0366 | 0 | 17 | 17 | 0 | 0.009 | 0.0005 | 0.001 | 0 | 0.624 | 0.581 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0357 | 0 | 17 | 17 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.624 | 0.582 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0357 | 0 | 17 | 17 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.625 | 0.582 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0358 | 0 | 17 | 17 | 0 | 0.006 | 0.0004 | 0.001 | 0 | 0.624 | 0.582 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0358 | 0 | 17 | 17 | 0 | 0.006 | 0.0004 | 0.001 | 0 | 0.624 | 0.582 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0361 | 0 | 17 | 17 | 0 | 0.01 | 0.0006 | 0.001 | 0 | 0.625 | 0.583 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0348 | 0 | 17 | 17 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.625 | 0.582 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0352 | 0 | 17 | 17 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.626 | 0.583 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0362 | 0 | 17 | 17 | 0 | 0.008 | 0.0005 | 0.001 | 0 | 0.625 | 0.582 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0357 | 0 | 17 | 17 | 0 | 0.008 | 0.0005 | 0.001 | 0 | 0.625 | 0.582 |
| `de79529` | 2026-12-20 | 3/3 | 0.0357 | 0 | 17 | 17 | 0 | 0.008 | 0.0005 | 0.001 | 0 | 0.626 | 0.583 |

### `test_ac6_001_desactivacion_del_ultimo_administrador`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-001] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC6: Al menos un administrador activo |
| Descripción del criterio | Debe existir siempre al menos un administrador activo: el sistema no debe permitir desactivar el último ni quitarle el rol, tampoco desde la administración de Django. Solo el superusuario da o quita el rol de administrador y edita la cuenta de otro administrador. Nadie puede desactivarse ni quitarse el rol de administrador a sí mismo. |
| Descripción del caso de prueba | Desactivación del último administrador (asegurar que el sistema rechaza desactivar al único administrador activo con un mensaje claro y que la cuenta sigue activa) |
| Nota | Desde el panel no se llega a este caso: solo un administrador abre el panel, y si es el único, lo frena antes la regla de no desactivarse a sí mismo. La regla del último administrador la sostienen el modelo (`Usuario.save`) y el servicio, que son los caminos de la administración de Django y del shell. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0076 | 0.0072 | 0.0076 | 0.00764 | 0.0076 | Mediana | 0.0084 | 100 |
| Verificación | 0.0011 | 0.001 | 0.0011 | 0.00109 | 0.0011 | Mediana | 0.0011 | 100 |
| Consultas DB | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| Lectura | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.005 | 0.004 | 0.005 | 0.00514 | 0.005 | Mediana | 0.006 | 100 |
| T. DB prom. | 0.0008 | 0.0007 | 0.0008 | 0.000838 | 0.0008 | Mediana | 0.001 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 1 | 1 | 1 | 1 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.0559 | 0.0557 | 0.0562 | 0.0562 | 0.0562 | Mediana | 0.0565 | 100 |
| Mem. final | 0.0342 | 0.034 | 0.0347 | 0.0347 | 0.0347 | Mediana | 0.0351 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0079 | 0.0011 | 6 | 6 | 0 | 0.006 | 0.001 | 0.001 | 1 | 0.0561 | 0.0347 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0079 | 0.0011 | 6 | 6 | 0 | 0.006 | 0.001 | 0.001 | 1 | 0.0565 | 0.035 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0079 | 0.0011 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.0563 | 0.0349 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0075 | 0.0011 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.056 | 0.0346 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0076 | 0.0011 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.0564 | 0.0349 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0076 | 0.0011 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.0562 | 0.0347 |
| `725d165` | 2026-11-10 | 3/3 | 0.0072 | 0.0011 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.0564 | 0.0349 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0074 | 0.0011 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.0557 | 0.0343 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0073 | 0.001 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.0565 | 0.035 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0073 | 0.001 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.0561 | 0.0347 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0078 | 0.0011 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.0564 | 0.035 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0078 | 0.0011 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.0561 | 0.0347 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0078 | 0.0011 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.0565 | 0.0351 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0077 | 0.0011 | 6 | 6 | 0 | 0.006 | 0.001 | 0.001 | 1 | 0.0562 | 0.0347 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0077 | 0.0011 | 6 | 6 | 0 | 0.006 | 0.001 | 0.001 | 1 | 0.0563 | 0.0348 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0084 | 0.0011 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.0563 | 0.0345 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0077 | 0.0011 | 6 | 6 | 0 | 0.006 | 0.001 | 0.001 | 1 | 0.0558 | 0.034 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0074 | 0.0011 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.0561 | 0.0343 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0074 | 0.0011 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.0561 | 0.0343 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0076 | 0.0011 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.0563 | 0.0345 |
| `de79529` | 2026-12-20 | 3/3 | 0.0076 | 0.0011 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.0559 | 0.0342 |

### `test_ac6_002_retiro_del_rol_al_ultimo_administrador`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC6-002] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC6: Al menos un administrador activo |
| Descripción del criterio | Debe existir siempre al menos un administrador activo: el sistema no debe permitir desactivar el último ni quitarle el rol, tampoco desde la administración de Django. Solo el superusuario da o quita el rol de administrador y edita la cuenta de otro administrador. Nadie puede desactivarse ni quitarse el rol de administrador a sí mismo. |
| Descripción del caso de prueba | Retiro del rol al último administrador (verificar que tampoco se puede quitar el rol de administrador al único administrador activo, desde el panel ni desde la administración de Django) |
| Nota | Igual que AC6-001: el retiro del rol lo frena la señal `m2m_changed` en los dos sentidos de la relación, que es lo que usa la administración de Django. Renombrar o borrar el grupo desde `/admin/auth/group/` no pasa por esa señal, por eso se prueba aparte. Desde el panel no hay camino al último administrador: el panel solo lo abre quien tiene el rol, y nadie puede quitarse el propio (AC6-005). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0367 | - | - | - | - | - | - | 0 |
| Verificación | 0.0004 | - | - | - | - | - | - | 0 |
| Consultas DB | 23 | - | - | - | - | - | - | 0 |
| Lectura | 17 | - | - | - | - | - | - | 0 |
| Escritura | 6 | - | - | - | - | - | - | 0 |
| T. DB total | 0.011 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.0005 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.001 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 2 | - | - | - | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 0.849 | - | - | - | - | - | - | 0 |
| Mem. final | 0.445 | - | - | - | - | - | - | 0 |

```text
AssertionError: Se pudo renombrar el grupo Administrador
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Media | Defecto real en `main` (`d9c19fc`): desde la administración de Django se puede borrar o renombrar el grupo "Administrador", y quedan 0 administradores activos; el panel echa a la ex administradora. Si se borra el grupo de otro rol, el panel crea la cuenta sin ese rol y avisa igual "Creaste la cuenta…".<br>Causa: la regla del último administrador se sostiene en `Usuario.save` y en una señal `m2m_changed`, y `admin.py` deja el registro por defecto de `Group`. Borrar el grupo elimina en cascada sus membresías sin `m2m_changed`, y renombrarlo hace que deje de llamarse `Rol.ADMINISTRADOR`.<br>Corrección: impedir que se borren o renombren los grupos de `Rol`, con un `GroupAdmin` propio de solo lectura o con señales `pre_delete` y `pre_save` sobre `Group`.<br>Impacto: solo el superusuario tiene ese camino y se repara creando de nuevo el grupo y asignándolo; no expone datos. El formulario de usuario de `/admin/` ya frena el retiro del rol y la desactivación. Si el equipo considera pérdida de datos la pérdida de las membresías, sube a Alta. |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0371 | 0.0004 | 23 | 17 | 6 | 0.011 | 0.0005 | 0.001 | 2 | 0.85 | 0.446 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.037 | 0.0004 | 23 | 17 | 6 | 0.009 | 0.0004 | 0.001 | 2 | 0.849 | 0.446 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0371 | 0.0004 | 23 | 17 | 6 | 0.009 | 0.0004 | 0.001 | 2 | 0.849 | 0.446 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.037 | 0.0004 | 23 | 17 | 6 | 0.01 | 0.0004 | 0.001 | 2 | 0.849 | 0.446 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0364 | 0.0004 | 23 | 17 | 6 | 0.008 | 0.0003 | 0.001 | 2 | 0.849 | 0.445 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0367 | 0.0004 | 23 | 17 | 6 | 0.011 | 0.0005 | 0.001 | 2 | 0.851 | 0.447 |
| `725d165` | 2026-11-10 | 0/2 | 0.0367 | 0.0004 | 23 | 17 | 6 | 0.012 | 0.0005 | 0.001 | 2 | 0.849 | 0.445 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0368 | 0.0004 | 23 | 17 | 6 | 0.008 | 0.0003 | 0.001 | 2 | 0.849 | 0.445 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0368 | 0.0004 | 23 | 17 | 6 | 0.01 | 0.0004 | 0.001 | 2 | 0.85 | 0.445 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0383 | 0.0004 | 23 | 17 | 6 | 0.011 | 0.0005 | 0.001 | 2 | 0.849 | 0.445 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0369 | 0.0004 | 23 | 17 | 6 | 0.012 | 0.0005 | 0.001 | 2 | 0.85 | 0.445 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0367 | 0.0004 | 23 | 17 | 6 | 0.01 | 0.0004 | 0.001 | 2 | 0.85 | 0.445 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0362 | 0.0004 | 23 | 17 | 6 | 0.007 | 0.0003 | 0.001 | 2 | 0.85 | 0.446 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0363 | 0.0004 | 23 | 17 | 6 | 0.01 | 0.0004 | 0.001 | 2 | 0.85 | 0.445 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0374 | 0.0004 | 23 | 17 | 6 | 0.011 | 0.0005 | 0.001 | 2 | 0.85 | 0.445 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0366 | 0.0004 | 23 | 17 | 6 | 0.01 | 0.0004 | 0.001 | 2 | 0.849 | 0.445 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0359 | 0.0004 | 23 | 17 | 6 | 0.009 | 0.0004 | 0.001 | 2 | 0.849 | 0.445 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0372 | 0.0004 | 23 | 17 | 6 | 0.012 | 0.0005 | 0.001 | 2 | 0.85 | 0.445 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.0367 | 0.0004 | 23 | 17 | 6 | 0.011 | 0.0005 | 0.001 | 2 | 0.849 | 0.445 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0362 | 0.0004 | 23 | 17 | 6 | 0.008 | 0.0003 | 0.001 | 2 | 0.85 | 0.446 |
| `de79529` | 2026-12-20 | 0/2 | 0.0367 | 0.0004 | 23 | 17 | 6 | 0.011 | 0.0005 | 0.001 | 2 | 0.849 | 0.445 |

### `test_ac6_003_desactivacion_con_otro_administrador`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-003] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC6: Al menos un administrador activo |
| Descripción del criterio | Debe existir siempre al menos un administrador activo: el sistema no debe permitir desactivar el último ni quitarle el rol, tampoco desde la administración de Django. Solo el superusuario da o quita el rol de administrador y edita la cuenta de otro administrador. Nadie puede desactivarse ni quitarse el rol de administrador a sí mismo. |
| Descripción del caso de prueba | Desactivación de un administrador cuando queda otro activo (comprobar que, si queda otro administrador activo, la desactivación sí se permite) |
| Nota | Costo explicado: `consultas_lectura` +2 en `fe9d8f1`, porque `es_administrador` pasó a consultar el rol (regla del primer administrador de esta historia). Es un costo de US-08 y no lleva ajuste. Si el caso abre el historial de validación, una de las dos lecturas de ese historial es evitable (Observación QA de US-07 AC3-001). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.035 | 0.0323 | 0.035 | 0.0344 | 0.035 | Mediana | 0.0359 | 100 |
| Verificación | 0.0046 | 0.0036 | 0.0046 | 0.00437 | 0.0046 | Mediana | 0.0048 | 100 |
| Consultas DB | 23 | 21 | 23 | 22.2 | 23 | Mediana | 23 | 100 |
| Lectura | 21 | 19 | 21 | 20.2 | 21 | Mediana | 21 | 100 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.008 | 0.006 | 0.008 | 0.0081 | 0.008 | Mediana | 0.011 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0003 | 0.000357 | 0.0003 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 5 | 5 | 5 | 5 | ≤2 | Absoluta | 5 | 63 |
| Mem. peak | 0.447 | 0.445 | 0.447 | 0.447 | 0.447 | Mediana | 0.449 | 100 |
| Mem. final | 0.252 | 0.248 | 0.251 | 0.251 | 0.251 | Mediana | 0.253 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0328 | 0.0036 | 21 | 19 | 2 | 0.008 | 0.0004 | 0.001 | 5 | 0.445 | 0.248 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0325 | 0.0036 | 21 | 19 | 2 | 0.01 | 0.0005 | 0.001 | 5 | 0.446 | 0.25 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0323 | 0.0039 | 21 | 19 | 2 | 0.008 | 0.0004 | 0.001 | 5 | 0.446 | 0.25 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0324 | 0.0038 | 21 | 19 | 2 | 0.007 | 0.0003 | 0.001 | 5 | 0.445 | 0.249 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0326 | 0.0038 | 21 | 19 | 2 | 0.008 | 0.0004 | 0.001 | 5 | 0.445 | 0.249 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0334 | 0.004 | 21 | 19 | 2 | 0.009 | 0.0004 | 0.001 | 5 | 0.447 | 0.25 |
| `725d165` | 2026-11-10 | 3/3 | 0.0334 | 0.004 | 21 | 19 | 2 | 0.009 | 0.0004 | 0.001 | 5 | 0.447 | 0.249 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0335 | 0.0039 | 21 | 19 | 2 | 0.006 | 0.0003 | 0.001 | 5 | 0.446 | 0.25 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0346 | 0.0048 | 23 | 21 | 2 | 0.008 | 0.0003 | 0.001 | 5 | 0.448 | 0.252 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0346 | 0.0048 | 23 | 21 | 2 | 0.008 | 0.0003 | 0.001 | 5 | 0.449 | 0.252 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0358 | 0.0047 | 23 | 21 | 2 | 0.009 | 0.0004 | 0.001 | 5 | 0.448 | 0.252 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0358 | 0.0047 | 23 | 21 | 2 | 0.009 | 0.0004 | 0.001 | 5 | 0.449 | 0.252 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0358 | 0.0047 | 23 | 21 | 2 | 0.009 | 0.0004 | 0.001 | 5 | 0.449 | 0.253 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0355 | 0.0047 | 23 | 21 | 2 | 0.011 | 0.0005 | 0.001 | 5 | 0.449 | 0.252 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0355 | 0.0047 | 23 | 21 | 2 | 0.008 | 0.0003 | 0.001 | 5 | 0.448 | 0.25 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0359 | 0.0046 | 23 | 21 | 2 | 0.007 | 0.0003 | 0.001 | 5 | 0.447 | 0.251 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0355 | 0.0047 | 23 | 21 | 2 | 0.006 | 0.0003 | 0.001 | 5 | 0.448 | 0.252 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0355 | 0.0048 | 23 | 21 | 2 | 0.007 | 0.0003 | 0.001 | 5 | 0.447 | 0.251 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0355 | 0.0048 | 23 | 21 | 2 | 0.007 | 0.0003 | 0.001 | 5 | 0.448 | 0.252 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.035 | 0.0046 | 23 | 21 | 2 | 0.008 | 0.0003 | 0.001 | 5 | 0.447 | 0.251 |
| `de79529` | 2026-12-20 | 3/3 | 0.035 | 0.0046 | 23 | 21 | 2 | 0.008 | 0.0003 | 0.001 | 5 | 0.447 | 0.252 |

### `test_ac6_004_bajas_simultaneas_de_administradores`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-004] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC6: Al menos un administrador activo |
| Descripción del criterio | Debe existir siempre al menos un administrador activo: el sistema no debe permitir desactivar el último ni quitarle el rol, tampoco desde la administración de Django. Solo el superusuario da o quita el rol de administrador y edita la cuenta de otro administrador. Nadie puede desactivarse ni quitarse el rol de administrador a sí mismo. |
| Descripción del caso de prueba | Bajas simultáneas de administradores (garantizar que si los dos únicos administradores se desactivan entre sí al mismo tiempo, al menos uno queda activo) |
| Nota | La simultaneidad se reproduce en secuencia: el segundo administrador actúa con la vista que tenía antes. En producción `impedir_quedar_sin_administrador` bloquea las filas (`SELECT … FOR UPDATE`) para que dos bajas a la vez se esperen. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.014 | 0.013 | 0.0138 | 0.0137 | 0.0138 | Mediana | 0.0142 | 100 |
| Verificación | 0.0012 | 0.0011 | 0.0012 | 0.00123 | 0.0012 | Mediana | 0.0013 | 100 |
| Consultas DB | 15 | 15 | 15 | 15 | 15 | Mediana | 15 | 100 |
| Lectura | 13 | 13 | 13 | 13 | 13 | Mediana | 13 | 100 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.007 | 0.006 | 0.007 | 0.00714 | 0.007 | Mediana | 0.008 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0005 | 0.000471 | 0.0005 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 4 | 4 | 4 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.0779 | 0.0779 | 0.0789 | 0.0789 | 0.0789 | Mediana | 0.0798 | 100 |
| Mem. final | 0.048 | 0.048 | 0.049 | 0.049 | 0.049 | Mediana | 0.0499 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0142 | 0.0012 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 4 | 0.0785 | 0.0487 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0142 | 0.0012 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 4 | 0.0785 | 0.0487 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0137 | 0.0013 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 4 | 0.0786 | 0.0487 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0138 | 0.0011 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 4 | 0.0796 | 0.0496 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0138 | 0.0013 | 15 | 13 | 2 | 0.008 | 0.0005 | 0.001 | 4 | 0.0789 | 0.049 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0138 | 0.0012 | 15 | 13 | 2 | 0.008 | 0.0005 | 0.001 | 4 | 0.0798 | 0.0499 |
| `725d165` | 2026-11-10 | 3/3 | 0.0138 | 0.0012 | 15 | 13 | 2 | 0.008 | 0.0005 | 0.001 | 4 | 0.0789 | 0.049 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0131 | 0.0013 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 4 | 0.0794 | 0.0495 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0131 | 0.0013 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 4 | 0.0786 | 0.0487 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0131 | 0.0013 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 4 | 0.0788 | 0.0489 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0142 | 0.0012 | 15 | 13 | 2 | 0.008 | 0.0005 | 0.001 | 4 | 0.0796 | 0.0497 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0142 | 0.0012 | 15 | 13 | 2 | 0.008 | 0.0005 | 0.001 | 4 | 0.079 | 0.0491 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0138 | 0.0012 | 15 | 13 | 2 | 0.008 | 0.0005 | 0.001 | 4 | 0.0793 | 0.0494 |
| `69c938b` | 2026-12-15 | 5/5 | 0.014 | 0.0012 | 15 | 13 | 2 | 0.008 | 0.0005 | 0.001 | 4 | 0.0793 | 0.0495 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0134 | 0.0012 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 4 | 0.0796 | 0.0497 |
| `7770bef` | 2026-12-15 | 5/5 | 0.014 | 0.0012 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 4 | 0.0782 | 0.0482 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0138 | 0.0012 | 15 | 13 | 2 | 0.008 | 0.0005 | 0.001 | 4 | 0.0786 | 0.0487 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0131 | 0.0013 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 4 | 0.0784 | 0.0485 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.013 | 0.0013 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 4 | 0.0796 | 0.0497 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0141 | 0.0012 | 15 | 13 | 2 | 0.008 | 0.0005 | 0.001 | 4 | 0.0781 | 0.0483 |
| `de79529` | 2026-12-20 | 3/3 | 0.014 | 0.0012 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 4 | 0.0779 | 0.048 |

### `test_ac6_005_autodesactivacion_y_retiro_del_propio_rol`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-005] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC6: Al menos un administrador activo |
| Descripción del criterio | Debe existir siempre al menos un administrador activo: el sistema no debe permitir desactivar el último ni quitarle el rol, tampoco desde la administración de Django. Solo el superusuario da o quita el rol de administrador y edita la cuenta de otro administrador. Nadie puede desactivarse ni quitarse el rol de administrador a sí mismo. |
| Descripción del caso de prueba | Autodesactivación y retiro del propio rol (impedir que un administrador desactive su propia cuenta o se quite a sí mismo el rol de administrador) |
| Nota | Costo explicado: `consultas_lectura` +3 en `fe9d8f1`, porque `es_administrador` pasó a consultar el rol (regla del primer administrador de esta historia). Es un costo de US-08 y no lleva ajuste. Si el caso abre el historial de validación, una de las dos lecturas de ese historial es evitable (Observación QA de US-07 AC3-001). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0909 | 0.0866 | 0.0915 | 0.0906 | 0.0915 | Mediana | 0.0929 | 100 |
| Verificación | 0.0055 | 0.0054 | 0.0056 | 0.0056 | 0.0056 | Mediana | 0.0058 | 100 |
| Consultas DB | 27 | 24 | 27 | 25.9 | 27 | Mediana | 27 | 100 |
| Lectura | 27 | 24 | 27 | 25.9 | 27 | Mediana | 27 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.013 | 0.009 | 0.012 | 0.0124 | 0.012 | Mediana | 0.017 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0005 | 0.000476 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 6 | 5 | 6 | 5.62 | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 0.578 | 0.572 | 0.578 | 0.577 | 0.578 | Mediana | 0.58 | 100 |
| Mem. final | 0.395 | 0.393 | 0.395 | 0.395 | 0.395 | Mediana | 0.398 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0866 | 0.0054 | 24 | 24 | 0 | 0.014 | 0.0006 | 0.001 | 5 | 0.572 | 0.393 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0875 | 0.0054 | 24 | 24 | 0 | 0.014 | 0.0006 | 0.001 | 5 | 0.573 | 0.394 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0878 | 0.0056 | 24 | 24 | 0 | 0.01 | 0.0004 | 0.001 | 5 | 0.573 | 0.393 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0886 | 0.0056 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 5 | 0.574 | 0.393 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0878 | 0.0056 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 5 | 0.575 | 0.394 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0888 | 0.0058 | 24 | 24 | 0 | 0.009 | 0.0004 | 0.001 | 5 | 0.575 | 0.395 |
| `725d165` | 2026-11-10 | 3/3 | 0.0888 | 0.0058 | 24 | 24 | 0 | 0.009 | 0.0004 | 0.001 | 5 | 0.575 | 0.395 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0897 | 0.0056 | 24 | 24 | 0 | 0.012 | 0.0005 | 0.001 | 5 | 0.575 | 0.396 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0926 | 0.0056 | 27 | 27 | 0 | 0.013 | 0.0005 | 0.001 | 6 | 0.58 | 0.396 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0926 | 0.0056 | 27 | 27 | 0 | 0.013 | 0.0005 | 0.001 | 6 | 0.58 | 0.397 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0929 | 0.0058 | 27 | 27 | 0 | 0.014 | 0.0005 | 0.001 | 6 | 0.579 | 0.398 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0929 | 0.0058 | 27 | 27 | 0 | 0.014 | 0.0005 | 0.001 | 6 | 0.579 | 0.396 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0929 | 0.0058 | 27 | 27 | 0 | 0.013 | 0.0005 | 0.001 | 6 | 0.58 | 0.397 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0915 | 0.0056 | 27 | 27 | 0 | 0.012 | 0.0004 | 0.001 | 6 | 0.58 | 0.397 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0915 | 0.0056 | 27 | 27 | 0 | 0.012 | 0.0004 | 0.001 | 6 | 0.579 | 0.396 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0918 | 0.0056 | 27 | 27 | 0 | 0.012 | 0.0004 | 0.001 | 6 | 0.578 | 0.396 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.092 | 0.0055 | 27 | 27 | 0 | 0.017 | 0.0006 | 0.001 | 6 | 0.577 | 0.395 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0921 | 0.0055 | 27 | 27 | 0 | 0.012 | 0.0004 | 0.001 | 6 | 0.578 | 0.395 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0921 | 0.0055 | 27 | 27 | 0 | 0.012 | 0.0004 | 0.001 | 6 | 0.578 | 0.396 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0909 | 0.0055 | 27 | 27 | 0 | 0.013 | 0.0005 | 0.001 | 6 | 0.577 | 0.395 |
| `de79529` | 2026-12-20 | 3/3 | 0.0909 | 0.0055 | 27 | 27 | 0 | 0.013 | 0.0005 | 0.001 | 6 | 0.578 | 0.395 |

### `test_ac6_006_asignacion_del_rol_de_administrador`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-006] |
| Archivo de implementación | src/personas/tests/test_gestion_de_usuarios.py |
| Criterio de aceptación | AC6: Al menos un administrador activo |
| Descripción del criterio | Debe existir siempre al menos un administrador activo: el sistema no debe permitir desactivar el último ni quitarle el rol, tampoco desde la administración de Django. Solo el superusuario da o quita el rol de administrador y edita la cuenta de otro administrador. Nadie puede desactivarse ni quitarse el rol de administrador a sí mismo. |
| Descripción del caso de prueba | Asignación y retiro del rol de administrador (verificar que solo el superusuario da o quita el rol de administrador y edita la cuenta de otro administrador) |
| Nota | Regla de ADR-08-01 (Aceptado): solo el superusuario da o quita el rol de administrador y cambia la cuenta de otro administrador, también para desactivarla.<br><br>Costo explicado: `consultas_lectura` +1 en `fe9d8f1`, porque `es_administrador` pasó a consultar el rol (regla del primer administrador de esta historia). Es un costo de US-08 y no lleva ajuste. Si el caso abre el historial de validación, una de las dos lecturas de ese historial es evitable (Observación QA de US-07 AC3-001). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.166 | 0.165 | 0.167 | 0.168 | 0.167 | Mediana | 0.17 | 100 |
| Verificación | 0.0092 | 0.0089 | 0.0092 | 0.00926 | 0.0092 | Mediana | 0.0095 | 100 |
| Consultas DB | 92 | 89 | 92 | 90.9 | 92 | Mediana | 92 | 100 |
| Lectura | 83 | 80 | 83 | 81.9 | 83 | Mediana | 83 | 100 |
| Escritura | 9 | 9 | 9 | 9 | 9 | Mediana | 9 | 100 |
| T. DB total | 0.035 | 0.019 | 0.035 | 0.0343 | 0.035 | Mediana | 0.044 | 100 |
| T. DB prom. | 0.0004 | 0.0002 | 0.0004 | 0.000371 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 15 | 15 | 15 | 15 | ≤2 | Absoluta | 15 | 0 |
| Mem. peak | 1.26 | 1.26 | 1.26 | 1.44 | 1.26 | Mediana | 3.09 | 100 |
| Mem. final | 0.782 | 0.777 | 0.78 | 0.954 | 0.78 | Mediana | 2.61 | 100 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.167 | 0.0089 | 89 | 80 | 9 | 0.044 | 0.0005 | 0.001 | 15 | 1.26 | 0.777 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.166 | 0.0089 | 89 | 80 | 9 | 0.044 | 0.0005 | 0.001 | 15 | 1.26 | 0.778 |
| `561bba1` | 2026-11-09 | 5/5 | 0.169 | 0.0092 | 89 | 80 | 9 | 0.036 | 0.0004 | 0.001 | 15 | 3.09 | 2.61 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.17 | 0.0092 | 89 | 80 | 9 | 0.041 | 0.0005 | 0.001 | 15 | 3.09 | 2.61 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.166 | 0.009 | 89 | 80 | 9 | 0.031 | 0.0003 | 0.001 | 15 | 1.26 | 0.778 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.167 | 0.0094 | 89 | 80 | 9 | 0.029 | 0.0003 | 0.001 | 15 | 1.26 | 0.78 |
| `725d165` | 2026-11-10 | 3/3 | 0.167 | 0.0094 | 89 | 80 | 9 | 0.029 | 0.0003 | 0.001 | 15 | 1.26 | 0.779 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.165 | 0.0092 | 89 | 80 | 9 | 0.029 | 0.0003 | 0.001 | 15 | 1.26 | 0.778 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.17 | 0.0095 | 92 | 83 | 9 | 0.019 | 0.0002 | 0.001 | 15 | 1.26 | 0.782 |
| `50acfac` | 2026-11-23 | 3/3 | 0.17 | 0.0094 | 92 | 83 | 9 | 0.019 | 0.0002 | 0.001 | 15 | 1.26 | 0.779 |
| `63c714a` | 2026-12-10 | 5/5 | 0.17 | 0.0095 | 92 | 83 | 9 | 0.04 | 0.0004 | 0.001 | 15 | 1.26 | 0.78 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.17 | 0.0095 | 92 | 83 | 9 | 0.04 | 0.0004 | 0.001 | 15 | 1.26 | 0.78 |
| `287be7d` | 2026-12-10 | 3/3 | 0.17 | 0.0095 | 92 | 83 | 9 | 0.036 | 0.0004 | 0.001 | 15 | 1.26 | 0.78 |
| `69c938b` | 2026-12-15 | 5/5 | 0.166 | 0.0093 | 92 | 83 | 9 | 0.038 | 0.0004 | 0.001 | 15 | 1.26 | 0.78 |
| `eed76db` | 2026-12-15 | 3/3 | 0.166 | 0.0093 | 92 | 83 | 9 | 0.038 | 0.0004 | 0.001 | 15 | 1.26 | 0.78 |
| `7770bef` | 2026-12-15 | 5/5 | 0.168 | 0.0093 | 92 | 83 | 9 | 0.028 | 0.0003 | 0.001 | 15 | 1.26 | 0.781 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.168 | 0.0091 | 92 | 83 | 9 | 0.039 | 0.0004 | 0.001 | 15 | 1.26 | 0.782 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.167 | 0.0092 | 92 | 83 | 9 | 0.035 | 0.0004 | 0.001 | 15 | 1.26 | 0.781 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.167 | 0.0092 | 92 | 83 | 9 | 0.035 | 0.0004 | 0.001 | 15 | 1.26 | 0.78 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.166 | 0.0092 | 92 | 83 | 9 | 0.035 | 0.0004 | 0.001 | 15 | 1.26 | 0.78 |
| `de79529` | 2026-12-20 | 3/3 | 0.166 | 0.0092 | 92 | 83 | 9 | 0.035 | 0.0004 | 0.001 | 15 | 1.26 | 0.782 |
