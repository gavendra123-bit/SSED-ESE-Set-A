#!/usr/bin/env python3
"""Generate the architecture diagram and Word report for the Online Bookstore ESE."""
import os
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "screenshots")
OUT = os.path.join(HERE, "Online_Bookstore_Report.docx")
DIAGRAM = os.path.join(SHOTS, "00-architecture.png")


def make_diagram():
    W, H = 1600, 760
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    bold = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
    reg = "/System/Library/Fonts/Supplemental/Arial.ttf"
    if not os.path.exists(reg):
        reg = bold
    f_title = ImageFont.truetype(bold, 38)
    f_box = ImageFont.truetype(bold, 24)
    f_sub = ImageFont.truetype(reg, 19)
    f_small = ImageFont.truetype(reg, 17)

    d.text((40, 24), "Online Bookstore on Kubernetes - Deployment and Monitoring Architecture", fill="#1f2937", font=f_title)

    def box(x, y, w, h, title, lines, fill, outline):
        d.rounded_rectangle((x, y, x + w, y + h), radius=18, fill=fill, outline=outline, width=3)
        d.text((x + 18, y + 14), title, fill="#111827", font=f_box)
        for i, line in enumerate(lines):
            d.text((x + 18, y + 52 + i * 26), line, fill="#374151", font=f_sub)

    def arrow(x1, y1, x2, y2, color="#2563eb", width=4):
        d.line((x1, y1, x2, y2), fill=color, width=width)
        import math
        ang = math.atan2(y2 - y1, x2 - x1)
        L = 13
        p1 = (x2 - L * math.cos(ang - 0.5), y2 - L * math.sin(ang - 0.5))
        p2 = (x2 - L * math.cos(ang + 0.5), y2 - L * math.sin(ang + 0.5))
        d.polygon([(x2, y2), p1, p2], fill=color)

    # Namespace boundary
    d.rounded_rectangle((40, 100, 1560, 720), radius=24, outline="#94a3b8", width=3)
    d.text((60, 112), "Kubernetes Namespace: bookstore", fill="#475569", font=f_sub)

    # User
    box(70, 190, 210, 120, "Student / User", ["Web browser", "http://<minikube-ip>:30080"], "#eff6ff", "#3b82f6")

    # Frontend
    box(350, 170, 310, 160, "Frontend (React + Nginx)", ["Deployment: frontend (2 replicas)", "Service: NodePort 30080", "Proxies /api, /health, /metrics"], "#ecfeff", "#0891b2")

    # Backend
    box(740, 170, 340, 160, "Backend (Node.js/Express)", ["Deployment: backend (2 replicas)", "Service: ClusterIP backend:3000", "Probes: /health, /metrics", "HPA: 2 to 5 replicas @ 60% CPU"], "#fefce8", "#ca8a04")

    # DB
    box(1180, 170, 310, 160, "PostgreSQL", ["Deployment: db (1 replica)", "Service: ClusterIP db:5432", "PVC: bookstore-db-pvc (1 Gi)", "ConfigMap + Secret + DNS"], "#fef2f2", "#dc2626")

    # Prometheus
    box(610, 470, 390, 180, "Prometheus", ["Service: NodePort 30090", "Scrapes bookstore-backend:3000", "and node cAdvisor metrics", "RBAC ServiceAccount"], "#fff7ed", "#ea580c")

    # Grafana
    box(1090, 470, 390, 180, "Grafana", ["Service: NodePort 30030", "Data source: Prometheus", "Dashboard: Online Bookstore Monitoring", "Alert: HTTP 5xx > 5% for 2m"], "#f5f3ff", "#7c3aed")

    arrow(280, 250, 350, 250)
    d.text((286, 218), "HTTP", fill="#2563eb", font=f_small)
    arrow(660, 250, 740, 250)
    d.text((668, 218), "/api/*", fill="#2563eb", font=f_small)
    arrow(1080, 250, 1180, 250)
    d.text((1096, 218), "SQL :5432", fill="#2563eb", font=f_small)
    arrow(910, 330, 820, 470)
    d.text((862, 388), "scrape /metrics", fill="#ea580c", font=f_small)
    arrow(1000, 560, 1090, 560, color="#7c3aed")
    d.text((1012, 528), "PromQL", fill="#7c3aed", font=f_small)
    d.text((60, 690), "All manifests are in k8s/ and the Prometheus scrape config is in prometheus/prometheus.yml", fill="#64748b", font=f_small)
    img.save(DIAGRAM)


def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def para_shade(paragraph, hex_color):
    pPr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    pPr.append(shd)


def add_code(doc, text):
    for line in text.strip("\n").split("\n"):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Inches(0.15)
        para_shade(p, "F1F5F9")
        r = p.add_run(line if line else " ")
        r.font.name = "Consolas"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0x47, 0x55, 0x69)


def add_picture(doc, filename, caption, width=6.2):
    path = os.path.join(SHOTS, filename)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Inches(width))
    add_caption(doc, caption)


def add_placeholder(doc, title, instructions):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    shade(cell, "FEF3C7")
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("PLACEHOLDER - PASTE SCREENSHOT HERE\n")
    r.bold = True
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(0x92, 0x40, 0x0E)
    r2 = p.add_run(title + "\n" + instructions)
    r2.font.size = Pt(9.5)
    r2.font.color.rgb = RGBColor(0x78, 0x35, 0x0F)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        run = hdr[i].paragraphs[0].add_run(h)
        run.bold = True
        run.font.size = Pt(9.5)
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(val))
            run.font.size = Pt(9)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    return h


def build():
    make_diagram()
    doc = Document()
    sections = doc.sections
    for s in sections:
        s.top_margin = Inches(0.7)
        s.bottom_margin = Inches(0.7)
        s.left_margin = Inches(0.8)
        s.right_margin = Inches(0.8)

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)
    for level, size in ((1, 18), (2, 14), (3, 12)):
        st = doc.styles[f"Heading {level}"]
        st.font.name = "Calibri"
        st.font.size = Pt(size)
        st.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)

    # Cover page
    for _ in range(3):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("DEPLOYMENT AND MONITORING OF AN ONLINE BOOKSTORE")
    r.bold = True
    r.font.size = Pt(24)
    r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Set A - ESE Report")
    r.bold = True
    r.font.size = Pt(18)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("SSED (AI316B) - Deployment of Fullstack Applications in Kubernetes")
    r.font.size = Pt(12)
    doc.add_paragraph()

    cover = doc.add_table(rows=0, cols=2)
    cover.alignment = WD_TABLE_ALIGNMENT.CENTER
    cover.style = "Table Grid"
    details = [
        ("Student Name", "____________________________"),
        ("University Roll Number", "____________________________"),
        ("Course / Exam", "SSED (AI316B) - ESE Set A"),
        ("Task", "Online Bookstore: Docker, Kubernetes, Prometheus and Grafana"),
        ("Maximum Marks", "100 (Q1: 50, Q2: 50)"),
        ("GitHub Repository", "https://github.com/gavendra123-bit/SSED-ESE-Set-A"),
        ("Date", "18 December 2026"),
    ]
    for k, v in details:
        cells = cover.add_row().cells
        cells[0].text = ""
        run = cells[0].paragraphs[0].add_run(k)
        run.bold = True
        run.font.size = Pt(10.5)
        shade(cells[0], "E2E8F0")
        cells[1].text = ""
        run = cells[1].paragraphs[0].add_run(v)
        run.font.size = Pt(10.5)

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Submitted for ESE evaluation through GitHub Pull Request and Moodle.")
    r.italic = True
    r.font.size = Pt(10)

    doc.add_page_break()

    # Contents
    heading(doc, "Contents", 1)
    contents = [
        "1. Introduction and Solution Architecture",
        "2. Q1 - Containerization and Kubernetes Deployment (50 Marks)",
        "   2.1 Dockerfiles and Container Images",
        "   2.2 Kubernetes Manifests and Deployment Steps",
        "   2.3 Verification, API Tests and Evidence",
        "   2.4 Q1 Marking Scheme Coverage",
        "3. Q2 - Monitoring, Dashboarding and Alerting (50 Marks)",
        "   3.1 Backend Metrics Endpoint",
        "   3.2 Prometheus Scrape Configuration and Targets",
        "   3.3 PromQL Queries and Interpretation",
        "   3.4 Grafana Dashboard",
        "   3.5 Grafana Alert Rule and Controlled Test",
        "   3.6 Q2 Marking Scheme Coverage",
        "4. Conclusion and Submission Checklist",
    ]
    for item in contents:
        p = doc.add_paragraph(item)
        p.paragraph_format.space_after = Pt(3)

    doc.add_page_break()

    # 1 Introduction
    heading(doc, "1. Introduction and Solution Architecture", 1)
    doc.add_paragraph(
        "The supplied Online Bookstore application contains a React/Vite frontend, a Node.js/Express "
        "REST backend, and a PostgreSQL database. The task is to containerize the application, deploy it "
        "on Kubernetes with production-style configuration, and monitor it with Prometheus and Grafana."
    )
    doc.add_paragraph(
        "The backend exposes /health, /api/books (GET and POST), /api/orders (POST) and /metrics. "
        "Prometheus metrics are implemented with prom-client and expose the http_requests_total counter "
        "with labels method, route and status_code, together with default Node.js process metrics."
    )
    add_picture(doc, "00-architecture.png", "Figure 0: Online Bookstore deployment and monitoring architecture", 6.5)
    doc.add_paragraph(
        "All resources are placed in the bookstore namespace. The frontend is exposed with NodePort 30080 "
        "(an Ingress for bookstore.local is also provided). Prometheus is exposed on NodePort 30090 and "
        "Grafana on NodePort 30030. The backend gets its PostgreSQL connection string through the "
        "DATABASE_URL environment variable, built from a ConfigMap and a Secret, and connects to the "
        "database through the Kubernetes Service DNS name db."
    )

    # 2 Q1
    doc.add_page_break()
    heading(doc, "2. Q1 - Containerization and Kubernetes Deployment (50 Marks)", 1)
    heading(doc, "2.1 Dockerfiles and Container Images", 2)
    doc.add_paragraph(
        "Backend image: The backend uses node:20-alpine, installs production dependencies only, copies the "
        "source code, runs as the non-root node user and starts with node src/server.js on port 3000."
    )
    add_code(doc, """FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install --omit=dev
COPY src ./src
ENV NODE_ENV=production
EXPOSE 3000
USER node
CMD ["node", "src/server.js"]""")
    doc.add_paragraph(
        "Frontend image: The frontend uses a multi-stage build. Stage 1 builds the React/Vite application "
        "with Node.js. Stage 2 serves the static dist/ output with nginx:1.27-alpine. nginx.conf proxies "
        "/api/, /health and /metrics to the backend Service."
    )
    add_code(doc, """FROM node:20-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]""")
    add_table(doc, ["Component", "Image name and tag", "Registry"], [
        ["Backend", "gavendra123-bit/bookstore-backend:1.0.0", "Docker Hub"],
        ["Frontend", "gavendra123-bit/bookstore-frontend:1.0.0", "Docker Hub"],
    ])
    add_code(doc, """docker build -t gavendra123-bit/bookstore-backend:1.0.0 ./backend
docker build -t gavendra123-bit/bookstore-frontend:1.0.0 ./frontend
docker login
docker push gavendra123-bit/bookstore-backend:1.0.0
docker push gavendra123-bit/bookstore-frontend:1.0.0""")
    doc.add_paragraph(
        "For a local Minikube cluster, the same images can also be loaded with minikube image build. "
        "The manifests use imagePullPolicy: IfNotPresent so both registry and local-image workflows work."
    )

    heading(doc, "2.2 Kubernetes Manifests and Deployment Steps", 2)
    add_table(doc, ["Manifest", "Kubernetes resources"], [
        ["k8s/00-namespace.yaml", "Namespace bookstore"],
        ["k8s/01-configmap.yaml", "ConfigMap bookstore-config: DB_HOST=db, DB_NAME=bookstore, DB_PORT=5432, APP_PORT=3000"],
        ["k8s/02-secret.yaml", "Secret bookstore-secret: POSTGRES_USER and POSTGRES_PASSWORD"],
        ["k8s/03-database-pvc.yaml", "PVC bookstore-db-pvc, 1 Gi, ReadWriteOnce"],
        ["k8s/04-database.yaml", "PostgreSQL Deployment (1 replica, PVC, probes, resources) and ClusterIP Service db:5432"],
        ["k8s/05-backend.yaml", "Backend Deployment (2 replicas, /health probes, requests/limits) and ClusterIP Service backend:3000"],
        ["k8s/06-frontend.yaml", "Frontend Deployment (2 replicas, requests/limits) and NodePort Service frontend:30080"],
        ["k8s/07-ingress.yaml", "Ingress bookstore-ingress for host bookstore.local"],
        ["k8s/08-hpa.yaml", "HorizontalPodAutoscaler for backend, 2-5 replicas at 60% CPU"],
        ["k8s/09-prometheus.yaml", "Prometheus ServiceAccount, RBAC, ConfigMap, Deployment and NodePort Service 30090"],
        ["k8s/10-grafana.yaml", "Grafana Deployment, Prometheus data source, alert rule provisioning and NodePort Service 30030"],
    ])
    doc.add_paragraph(
        "Key implementation details: the backend Deployment reads DB_HOST, DB_NAME, DB_PORT and the database "
        "credentials from the ConfigMap and Secret, and builds DATABASE_URL. The database Service is named db, "
        "so backend-to-database communication uses Kubernetes Service DNS (db.bookstore.svc.cluster.local). "
        "Readiness and liveness probes call /health on port 3000. CPU and memory requests and limits are set "
        "for frontend and backend containers. PostgreSQL data is stored on the PVC mounted at /var/lib/postgresql/data."
    )
    add_code(doc, """minikube start
kubectl apply -f k8s/
kubectl get pods,svc,pvc,ingress -n bookstore
minikube service frontend -n bookstore --url
kubectl port-forward -n bookstore svc/prometheus 9090:9090
kubectl port-forward -n bookstore svc/grafana 3000:3000""")
    doc.add_paragraph(
        "Application URLs: frontend http://$(minikube ip):30080 (or http://bookstore.local with ingress, "
        "or http://localhost:8080 through port-forward); Prometheus http://$(minikube ip):30090; "
        "Grafana http://$(minikube ip):30030 (admin/admin)."
    )

    heading(doc, "2.3 Verification, API Tests and Evidence", 2)
    doc.add_paragraph(
        "The application was built and tested locally with Docker Compose. The frontend loaded the seeded "
        "book catalogue from PostgreSQL through the backend, the /health endpoint returned status ok, and a "
        "demo order returned HTTP 201."
    )
    add_picture(doc, "01-frontend.png", "Figure 1: Bookstore frontend showing the seeded book catalogue served through the backend and PostgreSQL", 5.2)
    doc.add_paragraph("Real API responses observed during the local Docker Compose run:")
    add_code(doc, """$ curl http://localhost:8080/api/books
[{"id":1,"title":"The Kubernetes Book","author":"Nigel Poulton","price":"29.99",...},
 {"id":2,"title":"Designing Data-Intensive Applications","author":"Martin Kleppmann","price":"45.00",...}]

$ curl -X POST http://localhost:8080/api/orders -H 'Content-Type: application/json' -d '{"bookIds":[1]}'
{"message":"Demo order accepted","bookIds":[1],"orderId":"ORD-1797576129952"}

$ curl http://localhost:8080/health
{"status":"ok"}""")
    doc.add_paragraph(
        "On Minikube, the following commands verify the deployment. All Pods must be Running and Ready, "
        "the PVC must be Bound, and the expected Services must exist."
    )
    add_code(doc, """kubectl get pods -n bookstore
kubectl get svc -n bookstore
kubectl get pvc -n bookstore
kubectl get configmap,secret -n bookstore
kubectl get ingress -n bookstore
curl http://$(minikube ip):30080/api/books
curl -X POST http://$(minikube ip):30080/api/orders \\
  -H 'Content-Type: application/json' -d '{"bookIds":[1]}'
curl http://$(minikube ip):30080/health""")
    add_placeholder(doc, "kubectl get pods, svc, pvc -n bookstore on Minikube",
                    "Run the commands above on the Minikube machine and paste the terminal screenshot here. "
                    "The expected edit shows all Pods Running/Ready, Services db, backend, frontend, prometheus, "
                    "grafana, and PVC bookstore-db-pvc Bound.")

    heading(doc, "2.4 Q1 Marking Scheme Coverage", 2)
    add_table(doc, ["Requirement", "Where implemented"], [
        ["Frontend and backend Dockerfiles/builds", "backend/Dockerfile, frontend/Dockerfile (multi-stage); images built with Docker Compose"],
        ["Image tagging and registry push", "gavendra123-bit/bookstore-backend:1.0.0 and bookstore-frontend:1.0.0"],
        ["Namespace, Deployments and Services", "k8s/00, 04, 05, 06; frontend NodePort 30080, backend and db ClusterIP"],
        ["ConfigMap and Secret", "k8s/01-configmap.yaml, k8s/02-secret.yaml"],
        ["PostgreSQL PVC and persistence", "k8s/03-database-pvc.yaml mounted by the db Deployment"],
        ["Ingress/NodePort and connectivity", "k8s/06-frontend.yaml NodePort 30080 and k8s/07-ingress.yaml"],
        ["Resource requests/limits and probes", "k8s/04, 05, 06; backend /health liveness and readiness probes"],
        ["Demonstration and deployment evidence", "Frontend and API evidence in this report; Minikube placeholder above"],
        ["Documentation and submission quality", "README.md runbook, this report, screenshots, manifests and JSON export"],
    ])

    # 3 Q2
    doc.add_page_break()
    heading(doc, "3. Q2 - Monitoring, Dashboarding and Alerting (50 Marks)", 1)
    heading(doc, "3.1 Backend Metrics Endpoint", 2)
    doc.add_paragraph(
        "The backend already uses prom-client. collectDefaultMetrics() exposes process and Node.js metrics, "
        "and a middleware increments http_requests_total{method, route, status_code} for every request. "
        "The /metrics endpoint on port 3000 returns Prometheus text format. nginx also proxies /metrics to "
        "the backend for easy inspection through the frontend URL."
    )
    add_code(doc, """$ curl http://localhost:8080/metrics | grep http_requests_total
http_requests_total{method="GET",route="/api/books",status_code="200"} 78
http_requests_total{method="GET",route="/api/not-found",status_code="404"} 9
http_requests_total{method="POST",route="/api/orders",status_code="201"} 7""")
    doc.add_paragraph(
        "The sample above shows real counters collected while testing the app: successful book listing (200), "
        "missing route (404) and demo order creation (201). On Kubernetes, port-forward the backend Service "
        "and inspect /metrics: kubectl -n bookstore port-forward svc/backend 3000:3000, then curl http://localhost:3000/metrics."
    )

    heading(doc, "3.2 Prometheus Scrape Configuration and Targets", 2)
    doc.add_paragraph(
        "prometheus/prometheus.yml (also embedded in the prometheus-config ConfigMap in k8s/09-prometheus.yaml) "
        "defines three scrape jobs: prometheus, bookstore-backend (target backend.bookstore.svc.cluster.local:3000, "
        "label namespace=bookstore) and kubernetes-cadvisor (node cAdvisor metrics through the Kubernetes API for "
        "container CPU usage). Prometheus runs with a ServiceAccount and RBAC permissions to read nodes and services."
    )
    add_code(doc, """scrape_configs:
  - job_name: bookstore-backend
    metrics_path: /metrics
    static_configs:
      - targets: ['backend.bookstore.svc.cluster.local:3000']
        labels:
          namespace: bookstore
  - job_name: kubernetes-cadvisor
    scheme: https
    tls_config:
      ca_file: /var/run/secrets/kubernetes.io/serviceaccount/ca.crt
      insecure_skip_verify: false
    bearer_token_file: /var/run/secrets/kubernetes.io/serviceaccount/token
    kubernetes_sd_configs:
      - role: node
    relabel_configs:
      - action: labelmap
        regex: __meta_kubernetes_node_label_(.+)
      - target_label: __address__
        replacement: kubernetes.default.svc:443
      - source_labels: [__meta_kubernetes_node_name]
        regex: (.+)
        target_label: __metrics_path__
        replacement: /api/v1/nodes/${1}/proxy/metrics/cadvisor""")
    add_picture(doc, "02-prometheus-targets.png", "Figure 2: Prometheus - Targets page showing bookstore-backend and prometheus scrape targets as UP", 6.2)
    doc.add_paragraph(
        "Target verification: open http://$(minikube ip):30090/targets. Both Prometheus targets must show UP. "
        "The figure above shows the target state from the live Prometheus instance used during validation, with "
        "the bookstore-backend job scraping the backend /metrics endpoint."
    )

    heading(doc, "3.3 PromQL Queries and Interpretation", 2)
    doc.add_paragraph(
        "Query 1 - HTTP request rate: sum(rate(http_requests_total[5m])). This computes the average number of "
        "HTTP requests per second handled by the backend over the last 5 minutes. It is useful to see traffic "
        "spikes and to confirm that the application is receiving requests."
    )
    add_picture(doc, "03-promql-request-rate.png", "Figure 3: Prometheus query result for sum(rate(http_requests_total[5m]))", 6.2)
    doc.add_paragraph(
        "Query 2 - HTTP requests grouped by status code: sum by (status_code) (http_requests_total). This shows "
        "the total request count split by status code (for example 200, 201, 404). It helps identify client errors "
        "and server errors and is the basis for the 5xx alert."
    )
    add_picture(doc, "04-promql-status-code.png", "Figure 4: Prometheus query result for sum by (status_code) (http_requests_total)", 6.2)
    doc.add_paragraph(
        "Query 3 - CPU usage for containers in the bookstore namespace: "
        "sum(rate(container_cpu_usage_seconds_total{namespace=\"bookstore\", container!=\"\", container!=\"POD\"}[5m])). "
        "This shows total CPU cores used per second by application containers in the bookstore namespace. The data "
        "comes from the kubernetes-cadvisor scrape job, which reads kubelet cAdvisor metrics through the Kubernetes API."
    )
    add_placeholder(doc, "Query 3 CPU usage on Minikube (requires cAdvisor metrics)",
                    "Run the Query 3 expression in Prometheus on Minikube (http://$(minikube ip):30090) and paste the "
                    "screenshot here. Locally in Docker Compose this metric is not available because there is no Kubernetes "
                    "cAdvisor target.")

    heading(doc, "3.4 Grafana Dashboard", 2)
    doc.add_paragraph(
        "The Grafana dashboard is named Online Bookstore Monitoring, uid online-bookstore, and is exported as "
        "grafana/online-bookstore-dashboard.json. Grafana connects to Prometheus automatically through the provisioned "
        "data source (uid prometheus, URL http://prometheus.bookstore.svc.cluster.local:9090). The dashboard can also "
        "be imported from the JSON file with Dashboards -> New -> Import."
    )
    add_table(doc, ["Panel", "PromQL query", "Visualization"], [
        ["HTTP Request Rate", "sum(rate(http_requests_total{job=\"bookstore-backend\"}[5m]))", "Time series"],
        ["HTTP Requests by Status Code", "sum by (status_code) (http_requests_total{job=\"bookstore-backend\"})", "Time series"],
        ["Backend CPU Usage", "sum(rate(container_cpu_usage_seconds_total{namespace=\"bookstore\", container!=\"\", container!=\"POD\", pod=~\"backend-.*\"}[5m]))", "Time series"],
        ["Backend Pods Ready", "sum(kube_pod_status_ready{namespace=\"bookstore\", condition=\"true\", pod=~\"backend-.*\"})", "Stat"],
    ])
    add_picture(doc, "05-grafana-dashboard.png", "Figure 5: Grafana dashboard Online Bookstore Monitoring with request rate and status code panels showing live data", 6.5)
    doc.add_paragraph(
        "Note: The screenshot above was captured during validation in a local Docker environment where the Kubernetes "
        "cAdvisor and kube-state-metrics sources were not available, so the CPU and Backend Pods Ready panels show "
        "\"No data\". In the Minikube deployment, kubernetes-cadvisor supplies container CPU metrics and kube-state-metrics "
        "supplies kube_pod_status_ready; both panels then show data. The task permits the readiness panel only when "
        "kube-state-metrics is available."
    )
    add_placeholder(doc, "Grafana dashboard with all four panels populated on Minikube",
                    "After deploying k8s/ on Minikube and generating traffic, open the Online Bookstore Monitoring "
                    "dashboard and paste the full-page screenshot here.")

    heading(doc, "3.5 Grafana Alert Rule and Controlled Test", 2)
    doc.add_paragraph(
        "Rule name: Online Bookstore High HTTP 5xx Error Rate. Folder: Online Bookstore. Evaluation group: "
        "online-bookstore-alerts, evaluation interval 1m. Condition: value > 5 (percent) for 2m. noDataState is OK."
    )
    add_code(doc, """(
  sum(rate(http_requests_total{job="bookstore-backend", status_code=~"5.."}[5m]))
  /
  clamp_min(sum(rate(http_requests_total{job="bookstore-backend"}[5m])), 0.001)
) * 100
and
sum(rate(http_requests_total{job="bookstore-backend"}[5m])) > 0.017""")
    doc.add_paragraph(
        "Interpretation: the first part calculates the percentage of requests whose status code starts with 5 "
        "(5xx errors). clamp_min avoids division by zero when traffic is zero. The minimum-traffic condition "
        "(rate > 0.017 requests/sec, about 1 request per minute) prevents false alerts when no requests are being "
        "served; noDataState OK also treats missing data as normal. The rule is provisioned from the grafana-alerting "
        "ConfigMap in k8s/10-grafana.yaml and was loaded successfully by Grafana 11.2.0, where it appears as Normal."
    )
    add_picture(doc, "06-grafana-alert-rule.png", "Figure 6: Provisioned alert rule in Grafana Alerting (folder Online Bookstore, group online-bookstore-alerts, 1 normal, every 1m)", 6.2)
    doc.add_paragraph(
        "Controlled test: stop the database so backend requests return HTTP 500, generate traffic for at least "
        "2 minutes, watch the alert move from Normal to Pending to Firing, and then restore the database."
    )
    add_code(doc, """kubectl -n bookstore scale deployment db --replicas=0
for i in $(seq 1 60); do
  curl -s -o /dev/null http://$(minikube ip):30080/api/books
  sleep 1
done
# Watch Alerting -> Alert rules in Grafana (Normal -> Pending -> Firing)
kubectl -n bookstore scale deployment db --replicas=1""")
    add_placeholder(doc, "Alert rule Firing during controlled 5xx test",
                    "Run the controlled test above on Minikube, capture Grafana Alerting -> Alert rules showing the rule "
                    "in Firing state (or rule details page), and paste the screenshot here. Restore db replicas to 1 after the test.")

    heading(doc, "3.6 Q2 Marking Scheme Coverage", 2)
    add_table(doc, ["Requirement", "Where implemented"], [
        ["Backend metrics endpoint and instrumentation", "prom-client in backend; /metrics with http_requests_total and default metrics; sample output in section 3.1"],
        ["Prometheus scrape configuration and target verification", "prometheus/prometheus.yml and k8s/09-prometheus.yaml; Targets screenshot Figure 2"],
        ["Three PromQL queries and interpretation", "Section 3.3 with explanations and Figures 3-4 (Query 3 placeholder for cluster cAdvisor)"],
        ["Grafana data source and dashboard panels", "Provisioned data source, 4-panel dashboard JSON and Figure 5 (cluster panels placeholder)"],
        ["Alert rule configuration and demonstration", "Provisioned rule in k8s/10-grafana.yaml, min-traffic condition, Figure 6 and controlled test steps"],
        ["Documentation and evidence", "README.md, this report, dashboard JSON, Prometheus config and screenshots"],
    ])

    # 4 Conclusion
    doc.add_page_break()
    heading(doc, "4. Conclusion and Submission Checklist", 1)
    doc.add_paragraph(
        "The Online Bookstore application was containerized with optimized Dockerfiles, deployed with Kubernetes "
        "manifests covering namespace, Deployments, Services, ConfigMap, Secret, PVC, Ingress/NodePort, resource "
        "limits, probes and HPA, and instrumented for monitoring. Prometheus scrapes the backend and cAdvisor "
        "targets, Grafana displays the Online Bookstore Monitoring dashboard, and a provisioned alert rule detects "
        "HTTP 5xx error rates above 5 percent for 2 minutes while ignoring zero-traffic periods."
    )
    doc.add_paragraph("Submission checklist:")
    for item in [
        "Forked repository: https://github.com/gavendra123-bit/SSED-ESE-Set-A",
        "Pull Request URL: ____________________________________ (create PR to instructor repository and paste URL)",
        "Moodle: upload this report, repository URL, PR URL and screenshots.",
        "Before final submission, replace the yellow placeholder boxes with Minikube screenshots.",
        "Confirm Docker Hub images are pushed (or images are loaded into Minikube).",
        "Confirm kubectl pods, services and PVC are healthy and the alert rule test is completed.",
    ]:
        p = doc.add_paragraph(item, style="List Bullet")

    doc.save(OUT)
    print("Saved", OUT)


if __name__ == "__main__":
    build()
