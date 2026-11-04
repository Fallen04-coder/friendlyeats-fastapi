# FriendlyEats FastAPI — Sprint 1

App para promocionar restaurantes de la ciudad. En este sprint: CRUD completo de restaurantes
en **Firestore (emulador local)** con una app **FastAPI** y vistas HTML (Jinja2).
Fuera de alcance (sprints posteriores): autenticación, reseñas, imágenes subidas y despliegue.

## Requisitos
Python 3.11+, Git, Node.js (LTS), Java JDK 21+ y Firebase CLI (`npm install -g firebase-tools`).

## Instalación
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env          # Mac/Linux: cp .env.example .env
```
Edita `.env` y pon tu `FIREBASE_PROJECT_ID`.

## Firebase (una sola vez)
```bash
firebase login
firebase use --add              # elige tu proyecto de Firebase
```
`firebase.json` y `firestore.rules` ya vienen en el repositorio.

## Ejecución
```bash
# Terminal 1: emulador de Firestore (UI en http://localhost:4000)
firebase emulators:start --only firestore

# Terminal 2: aplicación (http://localhost:8000)
uvicorn app.main:app --reload

# Terminal 3 (opcional): 10 restaurantes de prueba
python -m scripts.seed

# Pruebas
pytest -v
```

## Rutas
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/health` | `{"status": "ok"}` |
| GET | `/` | Listado con filtros (ciudad, categoría, precio) y orden |
| GET | `/restaurants/new` | Formulario de alta |
| GET | `/restaurants/{id}` | Detalle |
| GET | `/restaurants/{id}/edit` | Formulario de edición |
| GET | `/api/v1/restaurants` | Lista paginada (`city`, `category`, `price`, `order_by`, `limit`, `start_after`) |
| POST | `/api/v1/restaurants` | Crea (201). `avgRating` y `numRatings` inician en 0 |
| GET | `/api/v1/restaurants/{id}` | Detalle (404 si no existe) |
| PATCH | `/api/v1/restaurants/{id}` | Actualiza solo campos permitidos |
| DELETE | `/api/v1/restaurants/{id}` | 204 o 404 |

Documentación interactiva de la API: http://localhost:8000/docs

## Arquitectura (por capas)
```
app/api/v1/restaurants.py   -> rutas HTTP (validan entrada, delegan al servicio)
app/main.py                 -> /health y vistas HTML (Jinja2)
app/services/               -> reglas de negocio (404, "no hay campos para actualizar")
app/repositories/           -> ÚNICO lugar que accede a Firestore
app/domain/                 -> esquemas Pydantic (validación) y modelos
app/core/                   -> configuración (.env) y cliente de Firestore
templates/ y static/        -> interfaz (HTML, CSS, JS)
tests/                      -> pruebas con un repositorio en memoria (no necesitan emulador)
scripts/seed.py             -> datos semilla
```

## Decisiones
- **Capas separadas**: si cambia la base de datos, solo se toca el repositorio.
- **Cliente de Firestore perezoso** (`get_db`): se crea al primer uso, no al importar; así las pruebas corren sin emulador.
- **Inyección de dependencias** (`Depends(get_service)`): las pruebas reemplazan el repositorio real por uno falso.
- **PATCH con `exclude_unset`**: solo se actualizan los campos enviados; `avgRating`/`numRatings` no son editables (`extra="forbid"`).
- **Paginación por cursor** (`start_after` + `next_cursor`), 20 por página, orden por `name` o `avgRating`.
- **Semilla con ID fijo** (`set()`): se puede ejecutar varias veces sin duplicar datos.
- **Credenciales fuera de Git**: `.env` y `secrets/` están en `.gitignore`; solo se sube `.env.example`.
- En producción, combinar filtros con `order_by` exige índices compuestos en Firestore; el emulador no los pide.
