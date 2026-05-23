# 🛡️ Smart Complaint Management System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-black?logo=flask)
![MySQL](https://img.shields.io/badge/MySQL-8.0-orange?logo=mysql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Kubernetes](https://img.shields.io/badge/Kubernetes-Ready-326CE5?logo=kubernetes&logoColor=white)
![Jenkins](https://img.shields.io/badge/CI/CD-Jenkins-D24939?logo=jenkins&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple?logo=bootstrap)

**A production-ready, full-stack complaint management portal built as a Final Year Capstone Project.**  
Featuring role-based access control, interactive analytics, PDF reporting, dark mode, Docker support, Kubernetes manifests, and a Jenkins CI/CD pipeline.

</div>

---

## 📋 Table of Contents

- [Project Overview](#-project-overview)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Quick Start (Local)](#-quick-start-local)
- [MySQL Setup](#-mysql-setup)
- [Docker Setup](#-docker-setup)
- [Kubernetes Setup](#-kubernetes-setup)
- [Jenkins CI/CD Setup](#-jenkins-cicd-setup)
- [Default Credentials](#-default-credentials)
- [API Endpoints](#-api-endpoints)
- [Screenshots](#-screenshots)
- [Future Enhancements](#-future-enhancements)

---

## 🌟 Project Overview

The **Smart Complaint Management System** is an enterprise-grade web application designed to streamline the process of submitting, tracking, managing, and resolving complaints. It provides a clean and intuitive interface for both end users and administrators with real-time analytics.

---

## ✨ Features

### 👤 User Features
- ✅ Register and log in with password hashing (Werkzeug PBKDF2)
- ✅ Submit new complaints with category, priority, and description
- ✅ View personal complaint history with search and filter
- ✅ Track complaint status via unique Tracking ID (e.g. `COMP-20260520-X82A`)
- ✅ View admin responses via inline modal dialog
- ✅ Update profile details and password
- ✅ Dashboard with personal stats and category donut chart

### 🛡️ Admin Features
- ✅ Full admin dashboard with 4 interactive Chart.js analytics:
  - Status Distribution (Donut)
  - Monthly Volume (Bar)
  - Priority Breakdown (Bar)
  - Category Breakdown (Horizontal Bar)
- ✅ View, filter, search, and paginate all complaints
- ✅ Update complaint status and priority
- ✅ Write or edit admin responses to complaints
- ✅ Delete complaints permanently
- ✅ User management: list all users, promote/demote roles, delete users
- ✅ One-click PDF report generation and download (via ReportLab)

### 🎨 UI/UX Features
- ✅ Premium modern design with Plus Jakarta Sans font
- ✅ Dark mode / Light mode toggle (persisted via `localStorage`)
- ✅ Responsive sidebar layout (mobile-friendly with hamburger toggle)
- ✅ Animated status and priority badges
- ✅ Auto-dismissing flash alert banners
- ✅ Real-time client-side table search and filter
- ✅ Sortable table columns
- ✅ Page loading animation overlay
- ✅ Glassmorphism card design system

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11, Flask 3.0, Flask-Login, Flask-WTF |
| Database | MySQL 8.0 (production), SQLite (local dev fallback) |
| ORM | SQLAlchemy 3.1 via Flask-SQLAlchemy |
| Frontend | HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons, Chart.js 4 |
| Templating | Jinja2 |
| PDF Reports | ReportLab |
| Auth | Werkzeug password hashing, CSRF via Flask-WTF |
| DevOps | Docker, Docker Compose, Kubernetes, Jenkins |

---

## 📁 Project Structure

```
complaint-management-system/
├── app/
│   ├── static/
│   │   ├── css/style.css          # Premium custom styles + dark mode
│   │   ├── js/main.js             # Theme, sidebar, table sort/filter
│   │   └── reports/               # Generated PDF reports (gitignored)
│   ├── templates/
│   │   ├── layouts/base.html      # Master layout with sidebar + navbar
│   │   ├── auth/                  # login.html, register.html
│   │   ├── admin/                 # dashboard.html, complaints.html,
│   │   │                          #   complaint_detail.html, users.html
│   │   ├── user/                  # dashboard.html, submit_complaint.html,
│   │   │                          #   history.html, track.html, profile.html
│   │   └── errors/                # 403.html, 404.html, 500.html
│   ├── routes/
│   │   ├── auth.py                # Login, Register, Logout
│   │   ├── user.py                # Dashboard, Submit, History, Track, Profile
│   │   ├── admin.py               # Admin CRUD, User Management
│   │   └── api.py                 # JSON stats, PDF report generation
│   ├── models/
│   │   ├── user.py                # User model
│   │   ├── complaint.py           # Complaint model
│   │   ├── response.py            # AdminResponse model
│   │   └── report.py              # Report log model
│   ├── services/
│   │   ├── stats.py               # Dashboard statistics aggregator
│   │   └── pdf_generator.py       # ReportLab PDF builder
│   ├── utils/
│   │   ├── helpers.py             # Tracking ID generator
│   │   └── email.py               # Mock email notification service
│   ├── forms/
│   │   └── auth_forms.py          # WTForms login and registration
│   ├── extensions.py              # SQLAlchemy, LoginManager, CSRF instances
│   └── __init__.py                # Flask application factory
├── config.py                      # App config with SQLite/MySQL toggle
├── run.py                         # Entrypoint with auto-seed
├── init.sql                       # MySQL schema init (for Docker)
├── requirements.txt
├── Dockerfile                     # Multi-stage production build
├── docker-compose.yml             # MySQL + Flask orchestration
├── Jenkinsfile                    # Full CI/CD pipeline
└── k8s/
    ├── configmap.yaml
    ├── secret.yaml
    ├── deployment.yaml            # Flask + MySQL Deployments + PVC
    ├── service.yaml               # NodePort + ClusterIP Services
    └── ingress.yaml               # Nginx Ingress with TLS-ready config
```

---

## 🚀 Quick Start (Local)

### Prerequisites
- Python 3.10+ installed
- `pip` available

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/complaint-management-system.git
cd complaint-management-system
```

### 2. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
python run.py
```

> The app auto-creates an SQLite database (`complaints.db`) and seeds demo users/complaints on first run.

### 5. Open in Browser
```
http://localhost:5000
```

---

## 🗄️ MySQL Setup

To use MySQL instead of SQLite:

### 1. Create the Database
```sql
CREATE DATABASE complaint_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'complaint_user'@'localhost' IDENTIFIED BY 'complaint_pass';
GRANT ALL PRIVILEGES ON complaint_system.* TO 'complaint_user'@'localhost';
FLUSH PRIVILEGES;
```

### 2. Set Environment Variables
```bash
export DB_TYPE=mysql
export DB_USER=complaint_user
export DB_PASSWORD=complaint_pass
export DB_HOST=localhost
export DB_PORT=3306
export DB_NAME=complaint_system
export SECRET_KEY=your-secure-secret-key
```

### 3. Run
```bash
python run.py
```

---

## 🐳 Docker Setup

### Prerequisites
- Docker Desktop installed and running

### Build and Run
```bash
# From the project root
docker-compose up --build
```

This starts:
- **MySQL 8.0** on host port `3307`
- **Flask app** on host port `5000`

### Access
```
http://localhost:5000
```

### Stop
```bash
docker-compose down
# To also remove volumes (clears database):
docker-compose down -v
```

---

## ☸️ Kubernetes Setup

### Prerequisites
- `kubectl` configured with a running cluster (Minikube, k3s, EKS, GKE, etc.)
- Nginx Ingress Controller installed
- Docker image pushed to Docker Hub

### 1. Push Image to Docker Hub
```bash
docker build -t yourdockerhub/complaint-system:latest .
docker push yourdockerhub/complaint-system:latest
```
> Update `image:` in `k8s/deployment.yaml` with your Docker Hub username.

### 2. Apply Manifests (in order)
```bash
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml
```

### 3. Verify
```bash
kubectl get pods -l app=complaint-system
kubectl get svc
kubectl get ingress
```

### 4. Access via NodePort (Minikube)
```bash
minikube service complaint-web-service --url
```

---

## 🔧 Jenkins CI/CD Setup

### 1. Prerequisites
- Jenkins installed with plugins: **Pipeline**, **Docker Pipeline**, **Kubernetes CLI**
- Configure these Jenkins Credentials:
  - `dockerhub-credentials` — Docker Hub username + password
  - `kubeconfig-credentials` — your cluster `~/.kube/config` file

### 2. Create Pipeline Job
1. New Item → **Pipeline**
2. Pipeline → **Pipeline script from SCM**
3. SCM: **Git** → your repo URL
4. Script Path: `Jenkinsfile`

### 3. Pipeline Stages
| Stage | Description |
|---|---|
| Clone Repository | Checks out source from SCM |
| Setup Python Environment | Creates virtualenv, installs dependencies |
| Lint & Code Quality | Runs `flake8` PEP-8 compliance checks |
| Run Unit Tests | Runs `pytest` with JUnit XML output |
| Docker Build | Builds tagged Docker image |
| Docker Push | Pushes to Docker Hub |
| Kubernetes Deploy | Applies K8s manifests, rolling update |
| Smoke Test | HTTP check against deployed endpoint |

---

## 🔑 Default Credentials

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `Admin@123` |
| User | `johndoe` | `User@123` |
| User | `janesmith` | `User@123` |

> ⚠️ Change all credentials before any public or production deployment.

---

## 📡 API Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/auth/login` | Public | Login page |
| `POST` | `/auth/login` | Public | Process login |
| `GET` | `/auth/register` | Public | Registration page |
| `POST` | `/auth/register` | Public | Process registration |
| `GET` | `/auth/logout` | User | End session |
| `GET` | `/user/dashboard` | User | User dashboard |
| `GET/POST` | `/user/submit` | User | Submit complaint |
| `GET` | `/user/history` | User | Paginated complaint history |
| `GET/POST` | `/user/track` | User | Track by tracking ID |
| `GET/POST` | `/user/profile` | User | View/update profile |
| `GET` | `/admin/dashboard` | Admin | Analytics dashboard |
| `GET` | `/admin/complaints` | Admin | All complaints (filter/page) |
| `GET/POST` | `/admin/complaints/<id>` | Admin | Detail view + manage |
| `POST` | `/admin/complaints/<id>/delete` | Admin | Delete complaint |
| `GET` | `/admin/users` | Admin | User management list |
| `POST` | `/admin/users/<id>/toggle-role` | Admin | Promote/demote user |
| `POST` | `/admin/users/<id>/delete` | Admin | Delete user |
| `GET` | `/api/stats/admin` | Admin | JSON system statistics |
| `GET` | `/api/stats/user` | User | JSON user statistics |
| `PATCH` | `/api/complaints/<id>/status` | Admin | AJAX status update |
| `POST` | `/api/reports/generate` | Admin | Generate + download PDF |

---

## 📸 Screenshots

> After running locally, take screenshots of the following pages and replace these placeholders:

| Page | Description |
|---|---|
| Login Page | Modern glassmorphism login card |
| User Dashboard | Stat cards + category donut chart |
| Submit Complaint | Interactive form with priority selector |
| Complaint History | Searchable + filterable table with pagination |
| Track Ticket | Timeline view with admin response |
| Admin Dashboard | 4 Chart.js analytics charts |
| Admin Complaint Detail | Status/priority update + response editor |
| Admin User Management | Role management table |

---

## 🔮 Future Enhancements

- [ ] Real SMTP email notifications (Flask-Mail integration)
- [ ] File/image attachment support for complaints
- [ ] Live WebSocket notifications using Flask-SocketIO
- [ ] SLA breach auto-escalation system
- [ ] Multi-language (i18n) support
- [ ] Complaint rating and feedback system after resolution
- [ ] Advanced report builder with date range and category filters
- [ ] OAuth 2.0 social login (Google, GitHub)
- [ ] Two-factor authentication (TOTP)
- [ ] Audit log for all admin actions
- [ ] Mobile app (React Native / Flutter) integration via REST API

---

## 📄 License

This project is developed as a Final Year Capstone Project for academic purposes.

---

<div align="center">
Built with ❤️ using Python Flask · Bootstrap 5 · Chart.js · SQLAlchemy · Docker · Kubernetes
</div>
