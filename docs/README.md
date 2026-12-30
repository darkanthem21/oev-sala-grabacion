# Documentación de la sala de grabación OEV

## Uso y operación

- [Instalación local](../README.md#instalación-local). Levantar el sistema y hacer la primera reserva.
- [Manuales por rol](uso.md). Accesos, instrucciones y versiones editables.
  - PDF · [Solicitante](manuales/Manual-Solicitante.pdf) · [Validador](manuales/Manual-Validador.pdf) · [Personal de apoyo](manuales/Manual-Apoyo.pdf) · [Administrador](manuales/Manual-Administrador.pdf)
- [Indicadores de uso](indicadores-us-18.md). Definiciones, períodos y cálculo de la ocupación.
- [Despliegue](despliegue.md). Instalación, correo, verificación y respaldos en el servidor del curso y el servidor propio.

## Desarrollo

- [Cómo contribuir](../CONTRIBUTING.md). Ramas, revisión y cierre de tareas.
- [Plantilla de revisión](../.github/pull_request_template.md). Criterios y evidencias para cada cambio.
- [Diagramas](diagramas.md). Arquitectura, modelo de datos y secuencias por historia.
- [Estilo visual](estilo.md). Colores, tipografías y componentes de la interfaz.
- [Casos de uso](casos-de-uso.md). Actores, casos de uso por historia y sus diagramas.
- [Casos de prueba](casos-de-prueba.md). Comandos de ejecución y formato de los casos documentados.
- [Decisiones](adr/adr-general.md). Registro de decisiones (ADR) y su estado. Las que tocan una sola historia están en [`adr/`](adr/), en `adr-us-XX-<slug>.md`, y las que ajustan casos porque cambió el sistema, en [`adr-pruebas.md`](adr/adr-pruebas.md).
- [Medición por commit](casos-de-prueba.md#medición-por-commit-medicion). Scripts de [`medicion/`](../medicion/) para repetir las métricas de cada historia.
- [Check-out](../src/uso/checkout/README.md). Estructura del módulo y registro del cierre.
- [Fuentes del PDF](../src/uso/checkout/fonts/README.md). Procedencia y licencias de las tipografías.
- [Licencia de Alpine.js](../src/static/js/vendor/alpine-LICENSE.md). Condiciones de distribución.

## Control de calidad

La carpeta [`tests/`](tests/) tiene un documento por historia, con los criterios
de aceptación, los pasos y el resultado esperado de cada caso. Cada caso tiene su
prueba en `src/`. Los casos de lo que todavía no existe se omiten con su motivo, y
los defectos conocidos se omiten en CI y se siguen ejecutando en local
([ADR-G-38](adr/adr-general.md#adr-g-38-defectos-conocidos-ci-los-omite-y-se-vigilan-en-producción)).

| Historia | Casos |
|---|---|
| [US-01 Inicio de sesión](tests/us-01-inicio-de-sesion.md) | 51 |
| [US-02 Solicitud de reserva](tests/us-02-solicitud-de-reserva.md) | 66 |
| [US-03 Notificación para confirmar la reserva solicitada](tests/us-03-notificacion-para-confirmar-la-reserva.md) | 20 |
| [US-04 Panel de administrador](tests/us-04-panel-de-administrador.md) | 32 |
| [US-05 Definición de áreas académicas](tests/us-05-definicion-de-areas-academicas.md) | 26 |
| [US-06 Prioridad entre áreas y disputa hasta el corte](tests/us-06-prioridad-entre-areas-y-disputa-hasta-el-corte.md) | 30 |
| [US-07 Panel de validación de solicitudes](tests/us-07-panel-de-validacion.md) | 32 |
| [US-08 Gestión de roles y usuarios](tests/us-08-gestion-de-roles-y-usuarios.md) | 42 |
| [US-09 Historial de Solicitudes (para el solicitante)](tests/us-09-historial-de-solicitudes-para-el-solicitante.md) | 19 |
| [US-10 Historial de Sanciones (para el solicitante)](tests/us-10-historial-de-sanciones-para-el-solicitante.md) | 21 |
| [US-11 Historial de Solicitudes (Validador)](tests/us-11-historial-de-solicitudes-validador.md) | 30 |
| [US-12 Historial de sanciones (Administrador)](tests/us-12-historial-de-sanciones-administrador.md) | 44 |
| [US-13 Revisar reportes de incidentes (Administrador)](tests/us-13-revisar-reportes-de-incidentes-administrador.md) | 32 |
| [US-14 Vista de bloques de horarios asignados al personal de apoyo](tests/us-14-bloques-del-personal-de-apoyo.md) | 26 |
| [US-15 Checkout de constancia](tests/us-15-checkout-de-constancia.md) | 34 |
| [US-16 Generar reporte de incidentes (PA)](tests/us-16-generar-reporte-de-incidentes-pa.md) | 32 |
| [US-17 Restringir bloques](tests/us-17-restringir-bloques.md) | 38 |
| [US-18 Indicador visual de ocupación](tests/us-18-indicador-visual-de-ocupacion.md) | 30 |
| [US-19 Exportar calendario y métricas](tests/us-19-exportar-calendario-y-metricas.md) | 30 |
| [US-20 Modificar el formulario de check-out](tests/us-20-modificar-el-formulario-de-check-out.md) | 22 |

Las métricas de rendimiento se generan en local y no se versionan. Lo que se
concluye de cada medición queda en los propios casos (Observación QA y Notas) y en
los ADR.

### Ciclo de QA

| Documento | Contenido |
|---|---|
| [qa-1](tests/qa-1-escribir-casos-de-prueba.md) | Escribir los casos de una historia. |
| [qa-2](tests/qa-2-medir-y-generar-el-informe.md) | Medir y generar el informe. |
| [qa-3](tests/qa-3-escribir-el-informe-de-conclusiones.md) | Escribir el informe de conclusiones, con esta [plantilla](tests/plantilla_informe_conclusiones.md). |
| [qa-4](tests/qa-4-consumir-los-informes-de-conclusiones.md) | Llevar cada hallazgo a su destino y borrar los informes. |
| [qa-5](tests/qa-5-trabajo-entre-ciclos.md) | El ciclo completo y el trabajo que deja entre mediciones. |
| [Informe rezagado 01](tests/informe_rezagado_01.md) | Lo que quedó sin destino en los últimos ciclos. |

## Evidencia histórica

### Revisiones técnicas de 2026

Los resultados corresponden a cada revisión. Algunos comandos citan pruebas que se retiraron después.

- [US-10](revision-us-10.md). Consulta y aplicación de sanciones al solicitante, 10 de diciembre.
- [US-11](revision-us-11.md). Historial de resoluciones y permisos, 10 de diciembre.
- [US-20](revision-us-20.md). Formulario y cierre de la sala, 2 de noviembre, con cambios del 6 de noviembre.
