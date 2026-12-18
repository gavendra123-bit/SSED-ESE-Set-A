# SET A — ESE Question Paper SSED (AI316B)

## Task: Deployment of Fullstack Applications in Kubernetes

| Particular | Details |
|---|---|
| Task | Deployment and Monitoring of an Online Bookstore |
| Duration | 3 Hours |
| Maximum Marks | 100 |
| Questions | 2 (50 marks each) |

## General Instructions

1. Attempt both questions. Both questions are based on the **same Online Bookstore application** supplied in the Set A starter project.
2. Use Minikube, Kind, or any available Kubernetes cluster.
3. Build and push application images to Docker Hub or another accessible container registry.
4. Use standard Kubernetes resources and YAML manifests. Do not use cloud-provider-specific services.
5. Use Ingress where available; otherwise use NodePort or `kubectl port-forward`.
6. Use the supplied React frontend, Node.js/Express backend, and PostgreSQL database as the application baseline.
7. You may modify the supplied source code and configuration to complete the tasks.
8. Submit source code, Dockerfiles, Kubernetes manifests, Prometheus configuration, Grafana dashboard export, screenshots, and a README containing URLs.
9. **Fork the Repository:** Before cloning the starter project, students must fork the official Set A repository into their own GitHub account.

10. **Clone Your Fork:** Clone the forked repository to your local system. Do not directly clone the instructor's original repository.

11. **Work on Your Fork:** Complete all tasks, including Dockerfiles, Kubernetes manifests, Prometheus configuration, Grafana dashboard exports, and documentation, within your forked repository.

12. **Commit and Push:** Commit your changes regularly with meaningful commit messages and push them to your forked GitHub repository.

13. **Create a Pull Request:** Once all tasks are completed, create a Pull Request (PR) from your forked repository to the original instructor repository.

14. **PR Documentation:** Include your name, university roll number, deployment details, application URL, and a summary of completed tasks in the Pull Request description.

15. **Final Submission:** Submit the following on Moodle:
    - GitHub repository URL (forked repository).
    - Pull Request URL.
    - Completed project source code and configuration files.
    - Screenshots and evidence of successful deployment and monitoring.
    - README.md containing setup instructions, application URLs, and verification steps.

**Important:** Submission through a GitHub Pull Request is mandatory. Submissions without a valid Pull Request will be considered incomplete.

---

# Q1. Containerization and Kubernetes Deployment of the Online Bookstore (50 Marks)

## Scenario

A university wants to deploy an Online Bookstore where students can browse books, view book details, and place demo orders.

The supplied starter application contains:

- **Frontend:** React with Vite.
- **Backend:** Node.js/Express REST API.
- **Database:** PostgreSQL.
- **API endpoints:** `/api/books`, `/api/orders`, `/health`, and `/metrics`.

Your task is to containerize the application and deploy it on Kubernetes.

### Part A — Docker Containerization (10 Marks)

1. Review the supplied frontend and backend source code.
2. Create or optimize Dockerfiles for the React frontend and Node.js backend.
3. Use a multi-stage build for the frontend and an appropriately optimized backend image.
4. Build and tag both images.
5. Push both images to Docker Hub or another accessible registry.
6. Ensure the backend receives its PostgreSQL connection string through environment variables.

### Part B — Kubernetes Deployment (30 Marks)

Create and apply Kubernetes manifests to deploy the application.

1. Create a Namespace named `bookstore`.
2. Create Deployments for frontend, backend, and PostgreSQL.
3. Create ClusterIP Services for backend and PostgreSQL.
4. Expose the frontend using Ingress or NodePort.
5. Create a ConfigMap for non-sensitive configuration such as database host, database name, and application port.
6. Create a Secret for PostgreSQL username and password.
7. Create a PVC for PostgreSQL data persistence.
8. Configure CPU and memory requests and limits for frontend and backend.
9. Configure liveness and readiness probes for the backend using `/health`.
10. Configure the application to use Kubernetes Service DNS for backend-to-database communication.
11. Verify that the frontend can retrieve the book catalogue and submit a demo order through the backend.

### Verification

- `kubectl get pods -n bookstore` shows the application Pods Running/Ready.
- `kubectl get svc -n bookstore` shows the expected Services.
- `kubectl get pvc -n bookstore` shows the database PVC Bound, where dynamic provisioning is available.
- The frontend is accessible through the configured URL or port-forward.
- The book catalogue loads and a demo order request returns a successful response.

### Q1 Deliverables

- Frontend and backend Dockerfiles.
- Docker image names and registry links.
- Namespace, Deployment, Service, ConfigMap, Secret, PVC, and Ingress/NodePort manifests.
- Screenshots or command output showing successful deployment.
- Application URL and test evidence for listing books and placing a demo order.

### Q1 Marking Scheme

| Component | Marks |
|---|---:|
| Frontend and backend Dockerfiles/builds | 6 |
| Image tagging and registry push | 4 |
| Namespace, Deployments and Services | 10 |
| ConfigMap and Secret | 4 |
| PostgreSQL PVC and persistence configuration | 4 |
| Ingress/NodePort and application connectivity | 4 |
| Resource requests/limits and health probes | 4 |
| Demonstration and deployment evidence | 4 |
| Documentation and submission quality | 4 |
| **Total** | **50** |

---

# Q2. Monitoring, Dashboarding and Alerting for the Online Bookstore (50 Marks)

## Scenario

The Online Bookstore has been deployed successfully. The university now wants to monitor application traffic, HTTP errors, and backend resource usage so that operational problems can be identified quickly.

Continue working with the **same Online Bookstore deployment from Q1**. Do not create a different application.

### Part A — Application Metrics and Prometheus (20 Marks)

1. Verify that the backend exposes Prometheus-compatible metrics at `/metrics`.
2. If required, instrument the backend using a Prometheus client library.
3. Ensure that the metrics include HTTP request counts and process/container metrics where available.
4. Configure Prometheus to scrape the backend Service in the `bookstore` Namespace.
5. Verify that the backend scrape target is `UP`.
6. Execute and explain these PromQL queries. Adjust label names only when your instrumentation uses different names.

**Query 1 — HTTP request rate**
```promql
sum(rate(http_requests_total[5m]))
```

**Query 2 — HTTP requests grouped by status code**
```promql
sum by (status_code) (http_requests_total)
```

**Query 3 — CPU usage for containers in the bookstore namespace**
```promql
sum(rate(container_cpu_usage_seconds_total{namespace="bookstore", container!="", container!="POD"}[5m]))
```

### Part B — Grafana Dashboard (15 Marks)

Connect Grafana to Prometheus and create a dashboard named **Online Bookstore Monitoring**.

Include the following panels:

1. HTTP request rate over time.
2. HTTP requests grouped by status code.
3. Backend CPU usage.
4. Backend Pod availability or readiness, if kube-state-metrics is available.

For each panel, provide a meaningful title, correct query, and suitable visualization.

### Part C — Alerting (10 Marks)

Create one Grafana alert rule:

- Alert condition: HTTP 5xx error rate exceeds 5% for 2 consecutive minutes.
- Use a minimum-traffic condition or explain how you avoid false alerts when no requests are being served.
- Configure an alert evaluation interval and a meaningful rule name.
- Demonstrate the alert rule using a controlled test condition or simulated metric if necessary. External email delivery is not required.

An example error-rate expression, if the relevant metric labels are available:

```promql
(
  sum(rate(http_requests_total{status_code=~"5.."}[5m]))
  /
  clamp_min(sum(rate(http_requests_total[5m])), 0.001)
) * 100
```

### Part D — Verification and Documentation (5 Marks)

1. Demonstrate the Prometheus target status.
2. Demonstrate all dashboard panels with collected data.
3. Show the configured alert rule and its evaluation status.
4. Submit the Prometheus configuration, Grafana dashboard JSON export, screenshots, and PromQL queries.

### Q2 Deliverables

- Backend metrics endpoint evidence.
- Prometheus scrape configuration.
- Three PromQL queries and their output screenshots.
- Grafana dashboard JSON export.
- Dashboard screenshots showing the required panels.
- Alert rule configuration and screenshot.
- Short README explaining how to reproduce the monitoring setup.

**Expected Outcome:** The deployed Online Bookstore is monitored through Prometheus, visualized in Grafana, and protected by an alert rule for elevated HTTP 5xx errors.

### Q2 Marking Scheme

| Component | Marks |
|---|---:|
| Backend metrics endpoint and instrumentation | 6 |
| Prometheus scrape configuration and target verification | 6 |
| Three PromQL queries and interpretation | 8 |
| Grafana data source and dashboard panels | 15 |
| Alert rule configuration and demonstration | 10 |
| Documentation and evidence | 5 |
| **Total** | **50** |

---

Best of Luck

---

# Solution — Online Bookstore on Kubernetes + Monitoring

## Application images

| Component | Image |
|---|---|
| Backend | `gavendra123-bit/bookstore-backend:1.0.0` |
| Frontend | `gavendra123-bit/bookstore-frontend:1.0.0` |

Docker Hub user: `gavendra123-bit`. Retag the images if you push to a different registry or account.

## Q1 — Containerization and Kubernetes Deployment

### 1. Build and push images

```bash
docker build -t gavendra123-bit/bookstore-backend:1.0.0 ./backend
docker build -t gavendra123-bit/bookstore-frontend:1.0.0 ./frontend

docker login
docker push gavendra123-bit/bookstore-backend:1.0.0
docker push gavendra123-bit/bookstore-frontend:1.0.0
```

If you use Minikube and do not want to push to Docker Hub, load the images into Minikube instead:

```bash
minikube image build -t gavendra123-bit/bookstore-backend:1.0.0 ./backend
minikube image build -t gavendra123-bit/bookstore-frontend:1.0.0 ./frontend
```

### 2. Local test with Docker Compose

```bash
docker compose up -d --build
curl http://localhost:8080/api/books
curl -X POST http://localhost:8080/api/orders -H 'Content-Type: application/json' -d '{"bookIds":[1]}'
docker compose down
```

Application URL: `http://localhost:8080`.

### 3. Deploy to Kubernetes

```bash
minikube start
kubectl apply -f k8s/00-namespace.yaml
kubectl apply -f k8s/01-configmap.yaml
kubectl apply -f k8s/02-secret.yaml
kubectl apply -f k8s/03-database-pvc.yaml
kubectl apply -f k8s/04-database.yaml
kubectl apply -f k8s/05-backend.yaml
kubectl apply -f k8s/06-frontend.yaml
kubectl apply -f k8s/07-ingress.yaml
kubectl apply -f k8s/08-hpa.yaml
kubectl apply -f k8s/09-prometheus.yaml
kubectl apply -f k8s/10-grafana.yaml
```

Or apply all files at once:

```bash
kubectl apply -f k8s/
```

### 4. What each manifest does

| File | Resources |
|---|---|
| `00-namespace.yaml` | Namespace `bookstore` |
| `01-configmap.yaml` | ConfigMap `bookstore-config` with `DB_HOST`, `DB_NAME`, `DB_PORT`, `APP_PORT` |
| `02-secret.yaml` | Secret `bookstore-secret` with PostgreSQL user and password |
| `03-database-pvc.yaml` | PVC `bookstore-db-pvc` (1Gi) for PostgreSQL data |
| `04-database.yaml` | PostgreSQL Deployment and ClusterIP Service `db` (port 5432) |
| `05-backend.yaml` | Backend Deployment (2 replicas, probes on `/health`, requests/limits) and ClusterIP Service `backend` (port 3000) |
| `06-frontend.yaml` | Frontend Deployment (2 replicas, requests/limits) and NodePort Service `frontend` (port 80, nodePort 30080) |
| `07-ingress.yaml` | Ingress `bookstore-ingress` for host `bookstore.local` |
| `08-hpa.yaml` | HorizontalPodAutoscaler for the backend (2 to 5 replicas, 60% CPU target) |
| `09-prometheus.yaml` | Prometheus ServiceAccount, RBAC, ConfigMap, Deployment, NodePort Service (30090) |
| `10-grafana.yaml` | Grafana Deployment, Provisioned Prometheus data source, alert rule, NodePort Service (30030) |

Backend gets the database connection string from the `DATABASE_URL` environment variable. It is built from the ConfigMap and Secret values and uses the Service DNS name `db.bookstore.svc.cluster.local` (short name `db` inside the namespace).

### 5. Verify deployment

```bash
kubectl get pods -n bookstore
kubectl get svc -n bookstore
kubectl get pvc -n bookstore
kubectl get ingress -n bookstore
kubectl get configmap,secret -n bookstore
```

Wait until all Pods are `Running` and `1/1 Ready`.

### 6. Application URLs

- Frontend (NodePort): `http://$(minikube ip):30080`
- Frontend (port-forward): run `kubectl -n bookstore port-forward svc/frontend 8080:80`, then open `http://localhost:8080`
- Prometheus: `http://$(minikube ip):30090`
- Grafana: `http://$(minikube ip):30030` (user `admin`, password `admin`)

If Ingress is enabled in Minikube (`minikube addons enable ingress`), add `$(minikube ip) bookstore.local` to `/etc/hosts` and open `http://bookstore.local`.

### 7. Test API through the frontend

```bash
curl http://$(minikube ip):30080/api/books
curl -X POST http://$(minikube ip):30080/api/orders \
  -H 'Content-Type: application/json' \
  -d '{"bookIds":[1]}'
curl http://$(minikube ip):30080/health
```

Expected: `/api/books` returns the seeded books, `/api/orders` returns `201` with `Demo order accepted`, `/health` returns `{"status":"ok"}`.

## Q2 — Monitoring, Dashboarding and Alerting

### 1. Backend metrics

The backend uses `prom-client` and already exposes:

- `http_requests_total{method, route, status_code}` — HTTP request counter
- `process_*` and `nodejs_*` default metrics from `collectDefaultMetrics()`
- `/metrics` on port 3000

Check manually:

```bash
kubectl -n bookstore port-forward svc/backend 3000:3000
curl http://localhost:3000/metrics | grep http_requests_total
```

### 2. Prometheus scrape configuration

`prometheus/prometheus.yml` (also mounted from ConfigMap `prometheus-config` in `k8s/09-prometheus.yaml`) has:

- `bookstore-backend`: scrapes `backend.bookstore.svc.cluster.local:3000/metrics`
- `kubernetes-cadvisor`: scrapes node cAdvisor metrics through the Kubernetes API for container CPU usage
- `prometheus`: scrapes itself

Verify target status: open Prometheus at `http://$(minikube ip):30090/targets`. The `bookstore-backend` target must be `UP`.

### 3. PromQL queries and explanation

**Query 1 — HTTP request rate**

```promql
sum(rate(http_requests_total[5m]))
```

Shows the average number of HTTP requests per second to the backend over the last 5 minutes.

**Query 2 — HTTP requests grouped by status code**

```promql
sum by (status_code) (http_requests_total)
```

Shows total requests split by status code (`200`, `201`, `404`, `500`, and so on).

**Query 3 — CPU usage for containers in the bookstore namespace**

```promql
sum(rate(container_cpu_usage_seconds_total{namespace="bookstore", container!="", container!="POD"}[5m]))
```

Shows total CPU cores used per second by containers in the `bookstore` namespace. This data comes from the `kubernetes-cadvisor` scrape job.

### 4. Grafana dashboard

1. Open Grafana at `http://$(minikube ip):30030` (login `admin` / `admin`).
2. The Prometheus data source `http://prometheus.bookstore.svc.cluster.local:9090` is provisioned automatically.
3. Go to **Dashboards -> New -> Import**, upload `grafana/online-bookstore-dashboard.json`, and select the Prometheus data source.
4. Dashboard name: **Online Bookstore Monitoring**.

Panels:

| Panel | Query | Visualization |
|---|---|---|
| HTTP Request Rate | `sum(rate(http_requests_total{job="bookstore-backend"}[5m]))` | Time series |
| HTTP Requests by Status Code | `sum by (status_code) (http_requests_total{job="bookstore-backend"})` | Time series |
| Backend CPU Usage | `sum(rate(container_cpu_usage_seconds_total{namespace="bookstore", container!="", container!="POD", pod=~"backend-.*"}[5m]))` | Time series |
| Backend Pods Ready | `sum(kube_pod_status_ready{namespace="bookstore", condition="true", pod=~"backend-.*"})` | Stat |

Note: the "Backend Pods Ready" panel needs `kube-state-metrics` (the task allows this: "if kube-state-metrics is available"). If it is not installed, enable it in Minikube (`minikube addons enable kube-state-metrics` or install the manifest) or keep the panel and explain it in the report.

Generate some traffic so the panels show data:

```bash
for i in $(seq 1 30); do curl -s http://$(minikube ip):30080/api/books > /dev/null; done
```

### 5. Alert rule

Rule name: **Online Bookstore High HTTP 5xx Error Rate**

- Error-rate expression:

```promql
(
  sum(rate(http_requests_total{job="bookstore-backend", status_code=~"5.."}[5m]))
  /
  clamp_min(sum(rate(http_requests_total{job="bookstore-backend"}[5m])), 0.001)
) * 100

and

sum(rate(http_requests_total{job="bookstore-backend"}[5m])) > 0.017
```

- Condition: value `> 5` (percent) for `2m` (2 consecutive minutes).
- Evaluation interval: `1m` (group `online-bookstore-alerts`).
- Minimum-traffic condition: the `and sum(rate(...)) > 0.017` part means the rule fires only when there are at least about 1 request per minute. When there is no traffic, the rule does not fire (no false alerts). `clamp_min(..., 0.001)` also prevents division by zero.
- `noDataState: OK` treats missing data as normal.

The rule is provisioned by `k8s/10-grafana.yaml` from the `grafana-alerting` ConfigMap. You can also create it in the UI: **Alerting -> Alert rules -> New alert rule**, set the query above, threshold `> 5`, pending period `2m`, evaluation group interval `1m`, folder `Online Bookstore`.

**Controlled test (no real failure needed):**

1. Stop the database to make backend requests return HTTP 500:

```bash
kubectl -n bookstore scale deployment db --replicas=0
for i in $(seq 1 60); do curl -s -o /dev/null http://$(minikube ip):30080/api/books; sleep 1; done
```

2. Watch the alert rule in Grafana (**Alerting -> Alert rules**). It goes from `Normal` to `Pending` and then `Firing` after about 2 minutes.
3. Restore the database and confirm the alert returns to `Normal`:

```bash
kubectl -n bookstore scale deployment db --replicas=1
```

Alternatively, use **Preview alert rule** in Grafana to show the evaluation result without changing the cluster.

### 6. Monitoring verification

- Prometheus targets: `http://$(minikube ip):30090/targets` shows `bookstore-backend` as `UP` and `kubernetes-cadvisor` as `UP`.
- Run the three PromQL queries in Prometheus UI (`http://$(minikube ip):30090`) and capture screenshots.
- Grafana dashboard **Online Bookstore Monitoring** shows all 4 panels with data.
- Grafana **Alerting -> Alert rules** shows the rule and its evaluation status.

### 7. Screenshots to capture

- `kubectl get pods,svc,pvc -n bookstore`
- Frontend page with books and a demo order alert
- `curl` output for `/api/books` and `/api/orders`
- Backend `/metrics` output
- Prometheus targets page
- Prometheus query results (3 PromQL queries)
- Grafana dashboard with all panels
- Grafana alert rule configuration and firing state

### 8. Teardown

```bash
kubectl delete namespace bookstore
docker compose down -v
```
