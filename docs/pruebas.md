# 1. Índice de Pruebas
El detalle técnico, precondiciones y el paso a paso de cada prueba se encuentran documentados en sus respectivos archivos dentro de la carpeta `tests/`.

## Historias de Usuario

<<<<<<< HEAD
| Historia | Quién la usa | Documento de pruebas |
|---|---|---|
| US-01 Inicio de sesión | Todos | [1-us-01.md](tests/1-us-01.md) |
| US-02 Solicitud de reserva | Solicitante | [1-us-02.md](tests/1-us-02.md) |
| US-04 Panel de administrador | Administrador | [1-us-04.md](tests/1-us-04.md) |
| US-07 Panel del validador | Validador | [1-us-07.md](tests/1-us-07.md) |
| US-09 Historial y retiro de solicitudes | Solicitante | [1-us-09.md](tests/1-us-09.md) |
| US-10 Historial de sanciones | Solicitante y administrador | [1-us-10.md](tests/1-us-10.md) |
| US-11 Historial de resoluciones | Validador y administrador | [1-us-11.md](tests/1-us-11.md) |
| US-12 Historial de sanciones (administrador) | Administrador | [1-us-12.md](tests/1-us-12.md) |
| US-14 Bloques del personal de apoyo | Personal de apoyo | [1-us-14.md](tests/1-us-14.md) |
| US-17 Bloquear fechas de la sala | Administrador | [1-us-17.md](tests/1-us-17.md) |
| US-20 Listado configurable y reportes de check-out | Administrador y personal de apoyo | [1-us-20.md](tests/1-us-20.md) |

La [revisión técnica de US-20](revision-us-20.md) documenta el análisis de
referencias, duplicaciones, compatibilidad y la verificación de la limpieza
del código de check-out.
=======
| Historia | Documento de pruebas |
|---|---|
| US-01 Inicio de sesión | [1-us-01.md](tests/1-us-01.md) |
| US-02 Solicitud de reserva | [1-us-02.md](tests/1-us-02.md) |
| US-04 Panel de administrador | [1-us-04.md](tests/1-us-04.md) |
| US-07 Panel del validador | [1-us-07.md](tests/1-us-07.md) |
| US-09 Historial y retiro de solicitudes | [1-us-09.md](tests/1-us-09.md) |
| US-14 Bloques del personal de apoyo | [1-us-14.md](tests/1-us-14.md) |
| US-17 Bloquear fechas de la sala | [1-us-17.md](tests/1-us-17.md) |
>>>>>>> 8346c80 (fix(personas): Casos de prueba se añaden para mejor verificación de criterio)

La [revisión técnica de US-11](revision-us-11.md) reúne la matriz de
trazabilidad del historial de resoluciones y su verificación.

## Estructura de los documentos

Cada documento enlazado en este índice sigue un formato estándar para asegurar la trazabilidad de la calidad del software:

1. **Historia de Usuario y Criterios de Aceptación (AC):**<br>Definición del requerimiento formal.
2. **Enfoque de Pruebas:**<br>Resumen de la estrategia aplicada a los criterios.<br>(UI, Happy Path, Casos Negativos, Seguridad)
3. **Casos de Prueba (Test Cases):**
   * **Setup (Precondiciones):** Estado necesario del sistema antes de ejecutar.
   * **Ejecución:** Pasos exactos que debe seguir el evaluador.
   * **Verificación (Oráculo):** Resultados esperados observables por el usuario o en el servidor.
   * **Teardown:** Limpieza posterior a la prueba.

> **Nota para evaluadores:** Para la correcta ejecución de los casos documentados aquí, se asume que el sistema está desplegado en un entorno local de desarrollo o pruebas controlado, tal como se especifica en el manual de despliegue.

# 2. Estrategia y Métricas de Pruebas

Respecto a la estructura general de pruebas automatizadas y recolección de métricas para el sistema.

## Stack de Pruebas
Las pruebas están construidas utilizando **`pytest`** y **`pytest-django`**.
- Las pruebas de cada módulo viven en su respectivo directorio `tests/` dentro de la aplicación de Django (ej. `src/solicitudes/tests/`, `src/personas/tests/`).
- La configuración base de las pruebas está definida en el archivo `pytest.ini` en la raíz del proyecto.

## Ejecución
Para ejecutar toda la batería de pruebas del proyecto, sitúate en la raíz del repositorio (donde vive `pytest.ini`) y ejecuta:

```sh
pytest
```

## Visualización y Auditoría de Métricas (`view_tests.py`)

El proyecto dispone de una herramienta interactiva de consola para auditar el rendimiento histórico y la estabilidad del código, complementando la ejecución estándar de pruebas.

### Almacenamiento Local de Datos

Durante la ejecución de las pruebas, un interceptor captura y registra métricas clave de rendimiento en el archivo `src/pruebas.csv`.

**Métricas extraídas:**
* Tiempos de ejecución por fases.
* Volumen total de consultas SQL.
* Consultas SQL duplicadas.
* Consumo de memoria RAM.

**Política de Control de Versiones:**
El archivo `src/pruebas.csv` es de uso **estrictamente local** y se encuentra excluido del repositorio (Git). Las diferencias en la capacidad de cómputo entre los equipos de los desarrolladores invalidan la comparación directa de tiempos de ejecución.

### Uso de la Herramienta

Para inicializar la interfaz de auditoría, ejecutar el siguiente comando desde la raíz del proyecto:

```bash
python src/view_tests.py
```

<<<<<<< HEAD
El script procesará el histórico del archivo `.csv` y presentará un menú interactivo. Al seleccionar una métrica, la consola desplegará una línea de tiempo para cada caso de prueba.

La herramienta está diseñada para no requerir esfuerzo cognitivo al auditar:

* **Ordenamiento estructurado:** Los datos se agrupan por nombre del caso de prueba y se ordenan cronológicamente en bloques delimitados.
* **Destacado automático:** La ejecución más reciente de cada prueba se identifica con una flecha (`->`) y texto cyan. Tu mirada siempre sabrá cuál es el estado actual frente a los registros anteriores en gris.
* **Precisión y visualización combinadas:** Cada línea muestra los valores numéricos exactos seguidos de una barra de proporción ASCII.
* **Semántica de colores:** Las barras apiladas utilizan colores para segmentar datos (ej. amarillo para *Setup*, verde para *Call*, magenta para *Teardown*) y alertan en rojo cuando existen problemas graves (como consultas duplicadas o alta retención de memoria que indique fugas).
=======
> **Nota para evaluadores:** El script procesa los datos de `pruebas.csv` y despliega un menú interactivo. Al seleccionar una métrica, el sistema genera una representación cronológica del rendimiento asociado a cada caso de prueba.
>>>>>>> 8346c80 (fix(personas): Casos de prueba se añaden para mejor verificación de criterio)
