# Week 2: Build and run the app locally

This week produces a usable local API before moving the same service to Docker and GKE. The app is a small task management API: users own tasks, and tasks have a constrained status. PostgreSQL runs in Docker Compose, while FastAPI runs in the Python environment managed by uv.

## Step 1: Check tools and Python 3.12

Install Docker Desktop and `uv` for your operating system. From the repository root, run:

```bash
uv --version
docker --version
docker compose version
uv python install 3.12
uv python pin 3.12
```

The `.python-version` file pins the project to Python 3.12. The current machine may have another Python version globally; `uv` selects the pinned interpreter for this project.

## Step 2: Install project dependencies

The repository contains `pyproject.toml`; running `uv sync` resolves the declared dependencies, creates `.venv`, and writes `uv.lock` on its first successful run. Commit `pyproject.toml` and `uv.lock` so teammates get repeatable installs.

```bash
uv sync
uv run python --version
```

Runtime dependencies include FastAPI, SQLAlchemy, the Psycopg 3 PostgreSQL driver, Pydantic Settings, email validation, and the Prometheus client. Ruff is a development dependency.

## Step 3: Configure and start PostgreSQL

Create the local environment file and start the database:

```bash
cp .env.example .env
docker compose up -d db
docker compose ps
```

Wait until `db` is healthy. `.env` points SQLAlchemy at `localhost:5432`. Do not commit `.env`; `.gitignore` excludes it. Share `.env.example` instead. If port 5432 is already occupied, change the host side of the Compose port mapping (for example `5433:5432`) and update the URL in `.env` to port 5433.

## Step 4: Start the API

```bash
uv run uvicorn app.main:app --reload
```

On startup, this Week 2 prototype creates its tables from the SQLAlchemy models. That is convenient locally; use database migrations such as Alembic before evolving schemas or deploying shared environments.

Visit:

- Swagger UI: <http://127.0.0.1:8000/docs>
- Health endpoint: <http://127.0.0.1:8000/health>
- Prometheus metrics: <http://127.0.0.1:8000/metrics>

## Step 5: Exercise the API

In Swagger UI, create a user with `POST /users`:

```json
{"email": "alex@example.com", "display_name": "Alex"}
```

Record the returned `id`, then create a task with `POST /users/{user_id}/tasks`:

```json
{
  "title": "Prepare the GKE deployment",
  "description": "Build the first Kubernetes manifests",
  "status": "todo"
}
```

Call `GET /users/{user_id}/tasks` and confirm it returns the stored task. Try `?status=todo` as a filter. Repeating a user email should return HTTP 409; invalid emails or task statuses should fail validation. Refresh `/metrics` after making requests and inspect `http_requests_total` and `http_request_duration_seconds`.

## Step 6: Stop and preserve local data

Stop Uvicorn with Ctrl+C, then stop PostgreSQL:

```bash
docker compose down
```

This stops containers and keeps the database volume. To intentionally remove the local database and all its data, use `docker compose down -v`.

## Troubleshooting

- **Connection refused:** Check `docker compose ps`; wait until PostgreSQL is healthy and ensure `.env` uses the mapped host port.
- **Missing `DATABASE_URL`:** Ensure `.env` exists in the repository root and was copied from `.env.example`.
- **Import errors:** Run commands from the directory containing `pyproject.toml`, then run `uv sync`.
- **Port already in use:** Change the host side of Compose's port mapping and the port in `.env` together.
- **Tables missing:** Confirm PostgreSQL is healthy, restart Uvicorn, and review its startup output.
- **Dependency mismatch:** Run `uv sync`; once `uv.lock` is committed, it records the exact resolved dependency versions.

## Week 2 completion checklist

- Python 3.12 selected by uv and dependencies installed from the project manifest.
- PostgreSQL reports healthy in Docker Compose.
- `/health`, `/docs`, and `/metrics` load locally.
- A user and task can be created and retrieved from PostgreSQL.
- `.env` remains untracked; `.env.example`, source, Compose config, and lockfile are committed.

## How this maps to the project

This week establishes the application behavior, configuration, persistence, and metrics endpoint. The next deployment work can package the same API in Docker, publish the image to Artifact Registry (the current GCP container registry service), and deploy it to GKE behind a Service and Ingress. Autoscaling and monitoring can then be demonstrated using Kubernetes metrics and the existing Prometheus endpoint.
