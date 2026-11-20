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

## GKE deployment handoff

The `k8s/` directory contains starter manifests for GKE Autopilot, Cloud SQL Auth Proxy, Workload Identity, the application Service and Ingress, and Managed Service for Prometheus collection. Before applying them, the deploying teammate must replace `PROJECT_ID`, `REGION`, `REPOSITORY`, `VERSION`, `INSTANCE_ID`, and `task-api.example.com` with actual values. Create a PostgreSQL database and user in Cloud SQL first.

Create a dedicated Google service account and grant it `roles/cloudsql.client` on the project. Bind it to the Kubernetes service account using Workload Identity (for Autopilot, the principal is `PROJECT_ID.svc.id.goog[task-api/task-api]`):

```bash
gcloud iam service-accounts create task-api-cloudsql
gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:task-api-cloudsql@${PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/cloudsql.client"
gcloud iam service-accounts add-iam-policy-binding \
  "task-api-cloudsql@${PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/iam.workloadIdentityUser" \
  --member="serviceAccount:${PROJECT_ID}.svc.id.goog[task-api/task-api]"
```

Create the cluster and enable managed Prometheus collection in GKE. Create the application Secret interactively so the database URL is not stored in Git (the Auth Proxy listens on localhost within the pod):

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/service-account.yaml
read -s DB_PASSWORD
kubectl -n task-api create secret generic task-api-secrets \
  --from-literal=database-url="postgresql+psycopg://task_api:${DB_PASSWORD}@127.0.0.1:5432/cloudapp"
unset DB_PASSWORD
```

Apply the manifests in this order after editing image and Cloud SQL placeholders:

```bash
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/migration-job.yaml
kubectl -n task-api wait --for=condition=complete job/task-api-migrate --timeout=5m
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml
kubectl apply -f k8s/managed-prometheus-podmonitoring.yaml
kubectl -n task-api get pods,service,ingress
```

Point DNS at the Ingress IP when provisioned. The API deployment uses two replicas and `/health` probes. The Cloud SQL proxy sidecar authenticates using the pod's Workload Identity. The `PodMonitoring` resource requires GKE Managed Service for Prometheus collection to be enabled. `k8s/` manifests are templates; they cannot be applied successfully until placeholders, IAM binding, database Secret, APIs, and cluster are prepared.

See [docs/week2-local-setup.md](docs/week2-local-setup.md) for detailed application steps and [docs/project-proposal.md](docs/project-proposal.md) for the proposal draft.
