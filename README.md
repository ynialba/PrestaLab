# PrestaLab

API Django REST para gestionar categorías, equipos y préstamos de laboratorio.

## Integrantes

- Bastián Tapia
- Juan Ossandón

## Requisitos

- Python 3.12 o posterior (Django 6.1 requiere Python >=3.12; desarrollo verificado con Python 3.14.10).
- pip (verificado con pip 26.2.2).
- Git.

## Instalación desde cero

Reemplaza `<URL_DEL_REPOSITORIO>` por la URL de clonación entregada para el proyecto.

```bash
git clone <URL_DEL_REPOSITORIO> PrestaLab
cd PrestaLab
python -m venv .venv
```

Activa el entorno virtual y luego instala dependencias:

```bash
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS/Linux (usa esta línea en lugar de la anterior)
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
```

Configura las cuentas locales y levanta el servidor:

```bash
# PowerShell
$env:PRESTALAB_ADMIN_PASSWORD = "DemoLab-Access-8427!"
$env:PRESTALAB_USUARIO1_PASSWORD = "demo1234"
$env:PRESTALAB_USUARIO2_PASSWORD = "demo1234"
python manage.py crear_usuarios_prueba
python manage.py runserver
```

En macOS/Linux, configura las mismas variables con `export VARIABLE=valor`.
El comando `crear_usuarios_prueba` es idempotente. Abre el admin en
<http://127.0.0.1:8000/admin/>.

## Credenciales de demostración

Solo para desarrollo local y evaluación. No reutilices estas contraseñas en
otros servicios ni las uses en producción.

| Usuario | Contraseña demo | Tipo |
| --- | --- | --- |
| `admin` | `DemoLab-Access-8427!` | Staff y superusuario |
| `usuario1` | `demo1234` | Usuario común |
| `usuario2` | `demo1234` | Usuario común |

El comando requiere `PRESTALAB_ADMIN_PASSWORD`. Las contraseñas de los usuarios
comunes se pueden configurar con `PRESTALAB_USUARIO1_PASSWORD` y
`PRESTALAB_USUARIO2_PASSWORD`.

## API: endpoints y acceso

Todos los endpoints de recursos requieren JWT; las rutas de emisión y renovación
de tokens son públicas. Sin autenticación se responde 401; una operación
autenticada sin permisos responde 403.

| Recurso | Método y ruta | Acceso | Resultado esperado |
| --- | --- | --- | --- |
| Token | `POST /api/token/` | Público | 200 con `access` y `refresh`; credenciales inválidas: 401 |
| Renovar token | `POST /api/token/refresh/` | Público | 200 con nuevo `access`; refresh inválido: 401 |
| Categorías | `GET /api/categorias/`, `GET /api/categorias/{id}/` | Usuario autenticado | 200 |
| Categorías | `POST /api/categorias/` | Staff | 201; usuario común: 403 |
| Categorías | `PUT`, `PATCH /api/categorias/{id}/` | Staff | 200; usuario común: 403 |
| Categorías | `DELETE /api/categorias/{id}/` | Staff | 204 si no tiene equipos; 409 si está referenciada |
| Equipos | `GET /api/equipos/`, `GET /api/equipos/{id}/` | Usuario autenticado | 200; incluye `disponible` |
| Equipos | `POST /api/equipos/` | Staff | 201; usuario común: 403 |
| Equipos | `PUT`, `PATCH /api/equipos/{id}/` | Staff | 200; usuario común: 403 |
| Equipos | `DELETE /api/equipos/{id}/` | Staff | 204 si no tiene historial; 409 si tiene préstamos |
| Préstamos | `GET /api/prestamos/` | Usuario autenticado | 200; cada usuario ve los propios y staff ve todos |
| Préstamos | `GET /api/prestamos/{id}/` | Propietario o staff | 200; préstamo ajeno: 403; inexistente: 404 |
| Préstamos | `POST /api/prestamos/` | Usuario autenticado | 201; equipo inválido, inactivo u ocupado: 400. `solicitante` se asigna desde el usuario autenticado |
| Devolución | `POST /api/prestamos/{id}/devolver/` | Propietario o staff | 200; devolución repetida: 400 |
| Préstamos | `PUT`, `PATCH`, `DELETE /api/prestamos/{id}/` | No permitido | 405 |

Los préstamos conservan su historial: al devolver uno, el equipo queda disponible
si está activo y no tiene otro préstamo vigente.

## Datos de prueba API

Con el servidor en `http://127.0.0.1:8000` y un access token válido, crea una
categoría:

```json
{
  "nombre": "Proyectores",
  "descripcion": "Proyectores del laboratorio"
}
```

Usa el `id` devuelto como `categoria` al crear el equipo:

```json
{
  "codigo": "PROY-001",
  "nombre": "Proyector de demostración",
  "categoria": 1,
  "descripcion": "Equipo para pruebas",
  "activo": true
}
```

El préstamo requiere el ID del equipo y no debe incluir `solicitante`:

```json
{
  "equipo": 1,
  "observacion": "Préstamo de demostración"
}
```

Reemplaza los IDs de ejemplo por los IDs devueltos por la API.

## Colección Postman y evidencias

Importa [`postman/PrestaLab.postman_collection.json`](./postman/PrestaLab.postman_collection.json).
En un entorno local de Postman define `baseUrl`,
`adminUsername`/`adminPassword`, `usuario1Username`/`usuario1Password` y
`usuario2Username`/`usuario2Password` usando las credenciales de demostración.
Ejecuta la colección en orden: genera IDs de prueba, comprueba los estados de la
matriz 1a-13 y limpia las variables de token al finalizar. No exportes el
entorno local con credenciales o tokens.

[`postman/evidencia_matriz.json`](./postman/evidencia_matriz.json) contiene las
solicitudes, datos enviados, estados, respuestas saneadas y resultado de la
ejecución HTTP local. No incluye tokens ni contraseñas.

## Uso de IA: recomendación revisada

Copilot recomendó aplicar una restricción única condicional para garantizar que
cada equipo tenga como máximo un préstamo vigente. Adoptamos la recomendación
en vez de depender solamente de la validación del serializador, porque la regla
también debe cumplirse cuando se escribe directamente con el ORM.

La comprobación incluyó tres niveles: `sqlmigrate` mostró el índice parcial de
SQLite con `WHERE fecha_devolucion IS NULL`; una solicitud API para un segundo
préstamo vigente recibió 400; y una inserción duplicada directa con el ORM
levantó `IntegrityError`. La prueba del ORM se ejecutó dentro de una transacción
revertida. El resto de recomendaciones y decisiones está en
[`docs/registro_ia.md`](./docs/registro_ia.md).
