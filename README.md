# Sala de grabación OEV

La Oficina de Educación Virtual (OEV) de la Facultad de Ciencias de la
Ingeniería de la UACh puede gestionar con este sistema las reservas de su
sala de grabación y registrar en qué condiciones queda después de cada uso.

| Rol | Qué puede hacer |
|---|---|
| Solicitante | Elegir fecha y bloques, enviar la solicitud, consultar el resultado y confirmar o cancelar la reserva. |
| Validador | Resolver solicitudes completas, decidir entre solicitudes que coinciden en un horario y consultar el historial. |
| Personal de apoyo | Revisar las reservas del día, registrar la asistencia y documentar el estado de la sala al cierre. |
| Administrador | Validar solicitudes, gestionar usuarios, unidades académicas y sanciones, definir horarios y reglas, y publicar el listado de cierre. |

[Manuales por rol](docs/uso.md) · [Índice de documentación](docs/README.md)

**Manuales en PDF**

[Solicitante](docs/manuales/Manual-Solicitante.pdf) · [Validador](docs/manuales/Manual-Validador.pdf) · [Personal de apoyo](docs/manuales/Manual-Apoyo.pdf) · [Administrador](docs/manuales/Manual-Administrador.pdf)

![Selección de fecha y dos bloques disponibles para una grabación](docs/uso/us-02/paso1-horario.png)

## Instalación local

Necesitas Git y Docker con Compose v2. Deja libres los puertos 8000 y 5432.
Para desarrollo basta con los dos archivos de Compose, sin crear un `.env`.

1. Clona el repositorio y entra a la carpeta.

   ```sh
   git clone https://github.com/darkanthem21/oev-sala-grabacion.git
   cd oev-sala-grabacion
   ```

2. Construye la imagen y levanta PostgreSQL, la aplicación y los recordatorios.

   ```sh
   docker compose -f docker-compose.yml -f docker-compose.desarrollo.yml up --build
   ```

3. Espera a que Django termine las migraciones e inicie el servidor. Abre
   [Administración](http://localhost:8000/configuracion/entrar/) con el correo
   y la contraseña de `DJANGO_SUPERUSER_EMAIL` y `DJANGO_SUPERUSER_PASSWORD`
   en [la configuración de desarrollo](docker-compose.desarrollo.yml).
   En una base nueva, el arranque crea esa cuenta y le da el rol Administrador.

### Primera reserva

Consulta los [primeros pasos de administración](docs/uso.md#primeros-pasos-en-un-sistema-recién-instalado) para configurar las demás cuentas.

1. En **Unidades**, crea una unidad activa. Para la OEV son Educación Continua
   Online y Decanatura.
2. En **Bloques**, abre **Semanal** y revisa la jornada inicial. Pulsa **+**
   junto a un día para agregar un horario. Deja **Solo para** sin marcar
   si todas las unidades pueden pedirlo. Comprueba que el horario aparezca
   en el [calendario público](http://localhost:8000/solicitar/calendario/).
3. En **Usuarios**, crea un solicitante de prueba y asígnale la unidad.
   Copia de la terminal el enlace para crear su contraseña. En desarrollo
   los correos se imprimen ahí.
4. Cierra la sesión, entra como [solicitante](http://localhost:8000/solicitante/entrar/)
   y [pide la sala](docs/uso.md#solicitar-una-reserva). Vuelve a Administración
   y comprueba que la solicitud aparezca en **Validación**.

Para detener los servicios, pulsa Ctrl+C en la terminal. Los datos quedan
en los volúmenes de Docker.

## Módulos

Cada módulo es una aplicación de Django dentro de [`src`](src/).

| Módulo | Responsabilidad |
|---|---|
| [`personas`](src/personas/) | Cuentas, roles, unidades académicas de cada usuario y sanciones. |
| [`agenda`](src/agenda/) | Jornada semanal, excepciones por fecha y bloqueos. |
| [`solicitudes`](src/solicitudes/) | Calendario público, reserva, resolución y confirmación de asistencia. `SolicitudBloque` vincula cada solicitud con sus bloques y `Acompanante` guarda el nombre y correo de cada acompañante. |
| [`uso`](src/uso/) | Reservas del día, asistencia efectiva, formulario de cierre, fotos e informes en PDF. |
| [`configuracion`](src/configuracion/) | Plazos, topes, textos y registro de cambios de los parámetros. |
| [`notificaciones`](src/notificaciones/) | Plantillas de correo. `avisar` llama directamente a `send_mail`. |

## Desarrollo

Python 3.13, Django 5.2 y PostgreSQL 17. Las plantillas usan HTMX y Alpine.js
sin compilar la interfaz. La imagen instala [las dependencias de la aplicación](requirements.txt).
Para ejecutar las pruebas fuera del contenedor, [requirements-dev.txt](requirements-dev.txt)
incluye esas dependencias y las de `pytest`.

[Cómo contribuir](CONTRIBUTING.md) · [Diagramas](docs/diagramas.md) · [Casos de prueba](docs/casos-de-prueba.md) · [Despliegue](docs/despliegue.md)

Equipo `VirtuNexo` · Taller de Ingeniería de Software (INFO282), 2026-2.
