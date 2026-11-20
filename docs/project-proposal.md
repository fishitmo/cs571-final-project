# Cloud Native Task API: Scalable Deployment on Google Kubernetes Engine

**Course project proposal**  
**Team:** [Team name and members]  
**Course:** CS571 Cloud Computing  
**Date:** [Submission date]

## Project Summary

We propose to design, containerize, and deploy a Python task management API on Google Kubernetes Engine (GKE). The project will use Docker to package a repeatable application image and Kubernetes to manage application replicas, service discovery, health checks, and scaling. An Ingress will provide a single external entry point and route requests to healthy application pods. PostgreSQL will persist users and their tasks. We will measure how the service behaves as request load and replica count change, and document the resulting tradeoffs in performance, availability, and resource use.

The project turns core cloud-native ideas into a working deployment: virtualization supplies the compute substrate, containers provide portable application packaging, orchestration maintains desired state, and load balancing distributes incoming traffic. Our primary goal is a demonstrable end-to-end system with reproducible configuration and evidence from controlled performance experiments.

## Problem and Objectives

Applications deployed on a single machine are difficult to scale and recover when demand increases or a process fails. Container orchestration addresses these problems by scheduling replicas across cluster nodes, replacing unhealthy instances, and adjusting capacity in response to resource pressure. A managed Kubernetes service also reduces the operational burden of maintaining the control plane.

Our objectives are to:

1. Build a Python 3.12 web API with validated endpoints and PostgreSQL persistence.
2. Package the API as a Docker image and publish it to Google Artifact Registry.
3. Run the image on GKE using Kubernetes Deployments, Services, health probes, and resource requests and limits.
4. Expose the API through an Ingress-based HTTP load balancer and demonstrate traffic reaching multiple replicas.
5. Configure Horizontal Pod Autoscaling and observe how replica count changes under load.
6. Collect application and cluster metrics, logs, and benchmark results to evaluate responsiveness and scaling behavior.

## Proposed System

The application will be a small Task API built with FastAPI, SQLAlchemy, and PostgreSQL. Its initial feature set will create and list users and their tasks, validate request fields, and filter tasks by status. The `/health` endpoint will support liveness and readiness checks, while `/metrics` will expose Prometheus-format request counters and latency histograms. The API also provides interactive documentation through Swagger UI.

For local development, the API runs in a uv-managed Python 3.12 environment and PostgreSQL runs in Docker Compose. For the cloud deployment, GKE will schedule the container image on Google Compute Engine-backed nodes. A Kubernetes Deployment will manage multiple API pods; a ClusterIP Service will provide stable in-cluster access; and an Ingress will route external HTTP traffic to the Service. GKE's managed load balancing will distribute requests among healthy backends. The database will be deployed or connected using a configuration appropriate to the available course project resources, with credentials provided through Kubernetes Secrets rather than embedded in the image.

The proposed request path is:

```text
Client → GKE Ingress / external load balancer → Kubernetes Service
       → FastAPI pod replicas → PostgreSQL
                           ↘ metrics and logs → monitoring tools
```

We will begin with a small, cost-conscious cluster and a modest replica count. Resource requests and limits will be set from observed local behavior, then adjusted using cloud measurements. HPA will use CPU utilization as its initial scaling signal. Monitoring will combine GCP Cloud Logging and Cloud Monitoring with Prometheus-compatible application metrics; Grafana may be used to present a dashboard if time and environment access permit.

## Work Plan and Milestones

| Week | Planned work and evidence |
| --- | --- |
| 1 | Confirm scope, architecture, repository, GCP project access, and deployment roles; document the planned service and data flow. |
| 2 | Implement and run the API locally with Python 3.12, uv, PostgreSQL, validation, health checks, and Prometheus metrics. Demonstrate CRUD workflow through Swagger UI. |
| 3 | Build the Docker image, verify it locally, publish it to Artifact Registry, and deploy the first Kubernetes Deployment and Service to GKE. |
| 4 | Configure Ingress and external traffic routing; verify connectivity and multiple healthy application replicas. Add TLS if the available domain and certificate workflow support it. |
| 5 | Configure HPA and monitoring; generate repeatable request loads and record latency, throughput, resource consumption, and replica changes. |
| 6 | Refine resource settings, review security and deployment configuration, complete the report and repository documentation, and prepare the live demonstration. |

This schedule follows the supplied six-week outline while reserving the duplicated Week 3 entries for successive deployment and ingress milestones.

## Evaluation and Success Measures

We will consider the project successful when the API can be reached through the Ingress, persists task data, and continues to serve requests from multiple pods. Deployment manifests and the container build will be checked into the code repository, along with setup instructions and the final benchmark procedure. We will test pod recovery by deleting an application pod and observing Kubernetes recreate it, and test scaling by generating load while watching HPA and cluster metrics.

Benchmarks will record the test configuration, request rate or concurrency, successful throughput, response-time percentiles, error rate, CPU and memory use, and pod count. We will compare a baseline replica configuration with an autoscaling run. Results will be reported as measurements from our specific test environment rather than generalized performance guarantees. The final assessment will address deployment correctness, load balancing, autoscaling behavior, fault recovery, code quality, documentation, and the quality of the evidence.

## Risks and Mitigation

Cloud quota, access, and cost may limit cluster size or test duration. We will keep the initial setup small, run experiments only for planned intervals, and remove billable resources after the demonstration. Database availability and credentials are separate concerns from API pod scaling; we will document the selected database topology and avoid claiming that a replicated API alone provides database high availability. TLS depends on having suitable DNS and certificate configuration, so HTTP routing and backend health will be demonstrated first. If managed Grafana or a full Prometheus stack is not feasible, GCP Cloud Monitoring plus the application's metrics endpoint will provide the core observability evidence.

## Deliverables

- A documented Python API and local development workflow.
- Dockerfile, dependency lockfile, and Kubernetes Deployment, Service, autoscaling, and Ingress manifests.
- A reproducible GCP deployment using GKE and Artifact Registry.
- Performance and scaling measurements with a description of test conditions.
- Final project report, architecture diagram, and live in-class demonstration.

Optional GitHub Actions or Cloud Build automation and expanded RBAC or Network Policy controls will be added after the required deployment and measurement objectives are met.
