# Documentación de la sala de grabación OEV

## Uso y operación

- [Instalación local](../README.md#instalación-local). Levantar el sistema y hacer la primera reserva.
- [Manual de uso](uso.md). Acceso y tareas de cada rol, desde la solicitud hasta el cierre de la sala.
- [Despliegue](despliegue.md). Instalación, correo, verificación y respaldos en el servidor del curso y el servidor propio.

## Desarrollo

- [Cómo contribuir](../CONTRIBUTING.md). Ramas, revisión y cierre de tareas.
- [Plantilla de revisión](../.github/pull_request_template.md). Criterios y evidencias para cada cambio.
- [Diagramas](diagramas.md). Arquitectura, modelo de datos y secuencias por historia.
- [Estilo visual](estilo.md). Colores, tipografías y componentes de la interfaz.
- [Casos de uso](tests/casos-de-uso.md). Actores, casos de uso por historia y sus diagramas.
- [Pruebas](pruebas.md). Comandos de ejecución y formato de los casos documentados.
- [Check-out](../src/uso/checkout/README.md). Estructura del módulo y registro del cierre.
- [Fuentes del PDF](../src/uso/checkout/fonts/README.md). Procedencia y licencias de las tipografías.
- [Licencia de Alpine.js](../src/static/js/vendor/alpine-LICENSE.md). Condiciones de distribución.

## Evidencia histórica

### Revisiones técnicas de 2026

Los resultados corresponden a cada revisión. Algunos comandos citan pruebas que se retiraron después.

- [US-10](revision-us-10.md). Consulta y aplicación de sanciones al solicitante, 10 de diciembre.
- [US-11](revision-us-11.md). Historial de resoluciones y permisos, 10 de diciembre.
- [US-20](revision-us-20.md). Formulario y cierre de la sala, 2 de noviembre, con cambios del 6 de noviembre.

### Evidencia de control de calidad

La carpeta [`tests/`](tests/) reúne evidencia de `QA` de la versión `50acfac` y los casos
documentados. Parte por la auditoría de cada historia para conocer los hallazgos
y las exclusiones. Los casos descritos incluyen pruebas que hoy están comentadas.

| Inicio de sesión | Contenido |
|---|---|
| [Auditoría de US-01](tests/qa-us-01-inicio-de-sesion.md) | Hallazgos y clasificación de fallas. |
| [Casos de US-01](tests/us-01-inicio-de-sesion.md) | Pasos y resultados esperados para el ingreso. |
| [Informe de US-01](tests/informe_us-01_50acfac.md) | Métricas de los 40 casos incluidos. |

| Solicitud de reserva | Contenido |
|---|---|
| [Auditoría de US-02](tests/qa-us-02-solicitud-de-reserva.md) | Defectos, falsos positivos y exclusiones. |
| [Casos de US-02](tests/us-02-solicitud-de-reserva.md) | Pasos y resultados esperados al pedir la sala. |
| [Informe de US-02](tests/informe_us-02_50acfac.md) | Métricas de los 48 casos incluidos. |
