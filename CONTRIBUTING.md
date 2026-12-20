# Cómo se trabaja en este repositorio

## Ramas

`main` siempre desplegable. Una rama por carta de Trello, sacada de `main`:

```
feat/us-02-solicitud-reserva
fix/us-07-doble-aprobacion
docs/manual-despliegue
```

Nada se integra por commit directo a `main`: todo entra por pull request.

## Commits

Conventional Commits, en español, con el módulo como scope:

```
feat(solicitudes): agregar la selección de bloques al formulario
fix(agenda): impedir reservar un bloque bloqueado
docs(despliegue): documentar el contenedor de recordatorios
test(uso): cubrir el check-out con ítems faltantes
```

Tipos: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`.

El cuerpo explica por qué se hizo así y qué se descartó, no qué cambió: el
diff ya dice qué. Un commit sin cuerpo es para lo que se explica solo.

## Pull requests

La plantilla se llena sola al abrir el PR. Un PR necesita:

1. La historia que cierra y los criterios de aceptación que cubre.
2. Una revisión aprobada de otro integrante (columna *Pair Review* del tablero).
3. Una prueba del cambio [en local](README.md#instalación-local).

El autor marca en la plantilla los puntos que ya verificó. El revisor comprueba
los resultados antes de aprobar los cambios.

Después del merge, GitHub Actions publica la imagen de `main`. Quien hace el
[despliegue](docs/despliegue.md) verifica la versión en el servidor y marca
el último punto de la lista. El despliegue automático en el servidor propio
requiere `DESPLIEGUE_AUTOMATICO=true`.

La carta pasa a *PO Review* cuando el PR está aprobado, y a *Done* cuando la
Product Owner valida contra los criterios de aceptación.

## Definition of Done

Una tarea está terminada cuando:

- [ ] Documentación actualizada: instrucciones de despliegue, manuales, y el documento de backlog si la historia cambió.
- [ ] Diagramas de comportamiento (secuencia) y de estructura (paquetes o componentes).
- [ ] Casos de prueba y resultados.
- [ ] Software versionado.
- [ ] Software desplegado.

## Qué no entra al repositorio

Credenciales, archivos `.env`, volcados de base de datos, datos personales
reales y documentos que ya viven en el Drive del equipo.
