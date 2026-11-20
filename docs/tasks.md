# Step-by-step project workload

This plan follows your chosen design: **FastAPI + Cloud SQL for PostgreSQL + GKE + GKE Ingress + Google Cloud Managed Service for Prometheus + Grafana**.

For the simplest GKE setup, use **GKE Autopilot** unless your instructor requires Standard mode. Google manages more of the node infrastructure in Autopilot. For the database connection, use the **Cloud SQL Auth Proxy with Workload Identity**; Google recommends the proxy for GKE connections because it provides IAM-based authentication and encryption. [docs.cloud.google.com](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/autopilot-overview?utm_source=chatgpt.com)

## Week 1 — Plan and prepare GCP

1. **Agree on the minimum application**
   - Use two tables: `users` and `tasks`.
   - Include a health endpoint, user creation and lookup, and task creation and listing.
   - Decide on a small set of sample records for the demo.
   - Keep authentication and extra features out of the first version.

2. **Set up the team’s project workspace**
   - Create or select one GCP project.
   - Decide who will manage GCP resources and who will review application code and manifests.
   - Create a shared Git repository with folders such as `app/`, `k8s/`, and `monitoring/`.

3. **Set a spending limit**
   - Create a GCP budget alert.
   - Agree on who can create or delete cloud resources.
   - Plan to delete billable resources after the demonstration.

4. **Enable the required GCP services**
   - Enable GKE, Artifact Registry, Cloud SQL, and Cloud Monitoring APIs.
   - Create a Docker repository in Artifact Registry.
   - Record the project ID, region, and repository name in your project notes.

**Checkpoint:** The team can access the GCP project, knows its budget, and has a repository for the project.

## Week 2 — Build the app and database locally

1. **Create the FastAPI app**
   - Implement `GET /health`.
   - Implement `POST /users` and `GET /users/{user_id}`.
   - Implement `POST /users/{user_id}/tasks` and `GET /users/{user_id}/tasks`.
   - Add input validation and clear error responses.

2. **Create the PostgreSQL schema**
   - `users`: ID, email, display name, created timestamp.
   - `tasks`: ID, user ID, title, status, created timestamp, updated timestamp.
   - Use a foreign key from tasks to users.
   - Add a simple database migration or documented schema setup.

3. **Add Swagger UI**
   - Confirm that `/docs` displays the API and lets you submit test requests.
   - Keep sample data non-sensitive.

4. **Add Prometheus metrics**
   - Expose `/metrics`.
   - Start with request count, request latency, and HTTP error count.
   - Use bounded metric labels such as method, route, and status code. Do not label metrics with email addresses or user IDs.

5. **Run the app locally**
   - Connect it to a local PostgreSQL instance.
   - Test the endpoints through `/docs`.
   - Verify `/health` and `/metrics`.

**Checkpoint:** FastAPI, PostgreSQL, Swagger UI, and metrics work locally before introducing GCP.

## Week 3 — Create GCP infrastructure and connect Cloud SQL

1. **Create a GKE cluster**
   - Choose Autopilot unless the course requires Standard.
   - Use a region and configuration that fit your budget and project requirements.

2. **Create the Cloud SQL PostgreSQL instance**
   - Choose a small configuration suitable for a class project.
   - Create the database and application database user.
   - Avoid exposing the database directly to the public internet.

3. **Configure the GKE-to-Cloud SQL connection**
   - Set up the Cloud SQL Auth Proxy and Workload Identity for the application.
   - Store database name and credentials in Kubernetes Secrets or another approved secret mechanism.
   - Do not place secrets in Git or the Docker image.

4. **Build and publish the Docker image**
   - Build the FastAPI image.
   - Tag it with a version, not just `latest`.
   - Push it to Artifact Registry.
   - Confirm that GKE can pull the image.

Cloud SQL supports connections from GKE through the Auth Proxy or private IP; the proxy is Google’s recommended option for improved authentication and encryption. [docs.cloud.google.com](https://docs.cloud.google.com/sql/docs/postgres/connect-kubernetes-engine?hl=en\&utm_source=chatgpt.com)

**Checkpoint:** The image is in Artifact Registry, and the app can connect to Cloud SQL from the cluster.

## Week 4 — Deploy on Kubernetes and expose the app

1. **Write the Kubernetes manifests**
   - Deployment for FastAPI.
   - Service for stable in-cluster access.
   - ConfigMap for non-secret settings.
   - Secret for sensitive database configuration.
   - Readiness and liveness probes using `/health`.
   - CPU and memory requests and limits.

2. **Deploy and inspect**
   - Apply the manifests.
   - Check that Pods become ready.
   - Review Pod logs for database or configuration errors.
   - Test the Service from inside the cluster.

3. **Configure GKE Ingress**
   - Create an Ingress that routes browser traffic to the app Service.
   - Wait for GKE to provision the external load balancer and obtain its address. GKE Ingress provisions a Google Cloud load balancer for traffic to the Kubernetes Services. [docs.cloud.google.com](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/ingress?utm_source=chatgpt.com)
   - Open `/docs` in a browser and submit a user and task request.
   - Verify that the records appear in PostgreSQL.

4. **Test recovery**
   - Delete one FastAPI Pod.
   - Confirm Kubernetes starts a replacement.
   - Reopen Swagger UI and confirm the application still responds.

**Checkpoint:** The deployed app is accessible at `/docs`, stores records in Cloud SQL, and recovers from a deleted Pod.

## Week 5 — Configure Prometheus and Grafana

1. **Enable Managed Service for Prometheus**
   - Turn on managed collection for the GKE cluster.
   - Configure collection for the FastAPI Pods’ `/metrics` endpoint.
   - Verify that application and GKE metrics are arriving.

Google recommends managed collection for GKE because it avoids operating and maintaining Prometheus servers yourself. [docs.cloud.google.com](https://docs.cloud.google.com/stackdriver/docs/managed-prometheus?utm_source=chatgpt.com)

2. **Deploy Grafana**
   - Deploy Grafana in GKE.
   - Configure its data source to query Google Cloud Managed Service for Prometheus.
   - Give Grafana appropriate access to query the metrics.
   - Set a Grafana login; do not expose the dashboard without authentication.

3. **Create a focused dashboard**
   - API requests per minute.
   - Request latency.
   - HTTP error count.
   - Pod CPU and memory.
   - Ready replica count and Pod restarts.

4. **Expose Grafana through Ingress**
   - Give the dashboard its own hostname or route.
   - Confirm both browser URLs work:
     - `https://<app-host>/docs`
     - `https://<grafana-host>/`
   - Configure TLS if time permits. Keep it optional if certificate setup threatens the core demo.

Google documents a Grafana query path for Managed Service for Prometheus, including when Grafana is running on GKE. [docs.cloud.google.com](https://docs.cloud.google.com/stackdriver/docs/managed-prometheus/query?utm_source=chatgpt.com)

**Checkpoint:** Grafana displays metrics from the deployed app and cluster, and both the app and dashboard open in a browser.

## Week 6 — Test, document, and rehearse the demo

1. **Run a controlled test**
   - Use Swagger UI to create and retrieve several users and tasks.
   - Record the approximate request volume and test duration.
   - Observe changes in Grafana.

2. **Test scaling if time permits**
   - Configure an HPA based on CPU utilization.
   - Run a modest load test.
   - Observe replica count and resource metrics.
   - Report scaling delays and limits instead of claiming production capacity.

3. **Prepare the report and repository**
   - Document the architecture and GCP services.
   - Include the app code, Dockerfile, Kubernetes manifests, database schema, and monitoring configuration.
   - Summarize test setup and results.
   - Remove credentials and other secrets from the repository.

4. **Rehearse the browser demo**
   - Open Swagger UI and create a task.
   - Open Grafana and show the new request metrics.
   - Send a few more requests and show the charts changing.
   - Optionally delete a Pod and show Kubernetes restoring it.
   - Keep the demo URLs and login details ready for class.

5. **Clean up after evaluation**
   - Delete resources the team no longer needs, especially billable GKE and Cloud SQL resources.
   - Confirm the GCP project is not continuing to incur charges.

## Suggested team split

If you have three or four members, divide ownership while keeping everyone familiar with the full system:

| Work area | Primary responsibility |
|---|---|
| FastAPI and database | Endpoints, schema, local testing, Cloud SQL connection |
| Docker and GKE | Dockerfile, Artifact Registry, Deployment, Service, probes |
| GCP networking | Cluster, Ingress, browser access, cost checks |
| Monitoring and report | Prometheus collection, Grafana dashboard, test results, documentation |

If you have fewer members, combine the last two roles. Have at least one teammate review each other person’s configuration so the group can explain the full deployment during the demo.