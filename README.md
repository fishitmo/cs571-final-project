# Cloud Native Task API

Week 2 local implementation for the CS571 cloud computing project. It uses Python 3.12, `uv`, FastAPI, SQLAlchemy, PostgreSQL, and Prometheus metrics. Docker Compose runs the API, database, Prometheus, and Grafana together.

## Prerequisites

- Docker Desktop with Docker Compose

## Run the containerized stack locally

```bash
cp .env.example .env
docker compose up --build
docker compose ps
```

Open <http://127.0.0.1:8000/docs>, <http://127.0.0.1:8000/health>, <http://127.0.0.1:8000/metrics>, <http://127.0.0.1:9090> (Prometheus), and <http://127.0.0.1:3000> (Grafana). Prometheus scrapes the API at `api:8000` over the Compose network. Add a Prometheus data source in Grafana with URL `http://prometheus:9090`.

Use Swagger UI to create a user with `POST /users`, then create and list tasks under `/users/{user_id}/tasks`. Stop the stack with Ctrl+C or `docker compose down`; the named volume preserves database data. Use `docker compose down -v` only when you want to erase it.

## Build and publish to Google Artifact Registry

Set these values for your GCP project and chosen region/repository:

```bash
export PROJECT_ID="your-gcp-project-id"
export REGION="us-central1"
export REPOSITORY="task-api"
export IMAGE="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}/task-api:v1"

gcloud auth login
gcloud config set project "$PROJECT_ID"
gcloud services enable artifactregistry.googleapis.com
gcloud artifacts repositories create "$REPOSITORY" --repository-format=docker --location="$REGION" --description="Cloud Native Task API images"
gcloud auth configure-docker "${REGION}-docker.pkg.dev"
docker build -t "$IMAGE" .
docker push "$IMAGE"
```

Create the Artifact Registry repository once; if it already exists, skip its create command. Use the resulting image reference in a GKE Deployment. Supply `DATABASE_URL` through Kubernetes configuration or Secrets; do not bake `.env` or credentials into the image. GKE also needs a reachable PostgreSQL instance and permission to pull from Artifact Registry.

See [docs/week2-local-setup.md](docs/week2-local-setup.md) for detailed application steps and [docs/project-proposal.md](docs/project-proposal.md) for the proposal draft.
