# ServiceDesk

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![CI](https://github.com/secondwind92/ServiceDesk/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.12-3776AB)
![React](https://img.shields.io/badge/React-61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1)
![Docker](https://img.shields.io/badge/Docker-2496ED)

## Overview

ServiceDesk is a full-stack IT service management (ITSM) portfolio application for managing tickets, incidents, service requests, assets, and service-level agreements. It combines a React frontend, FastAPI REST API, PostgreSQL database, and containerized local deployment.

## Application Screenshots

### Dashboard
![Dashboard](docs/screenshots/dashboard.png)

### Ticket Management
![Ticket Management](docs/screenshots/tickets.png)

### Asset Management
![Asset Management](docs/screenshots/assets.png)

### SLA Management
![SLA Management](docs/screenshots/sla.png)

### Analytics
![Analytics](docs/screenshots/analytics.png)

### Authentication
![Authentication](docs/screenshots/login.png)

## Features

- Ticket, incident, service request, problem, change, and department management
- Asset tracking and knowledge base
- Configurable SLA targets and overdue monitoring
- Workload analytics, global search, and CSV reporting
- JWT authentication, Argon2 password hashing, role-based access control, and login rate limiting
- Administrator-controlled fictional demo data: 150 tickets, 100 assets, and 25 articles

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite, CSS |
| Backend | Python 3.12, FastAPI, SQLAlchemy |
| Database | PostgreSQL 16 |
| Authentication | JWT, Argon2 |
| Deployment | Docker Compose |
| Testing | Pytest, HTTPX |
| CI | GitHub Actions |

## System Architecture

```mermaid
flowchart LR
    U[Web Browser] --> F[React Frontend]
    F -->|HTTP / JSON| A[FastAPI REST API]
    A --> S[Authentication and Authorization]
    S --> B[ITSM Business Logic]
    B --> O[SQLAlchemy ORM]
    O --> D[(PostgreSQL)]
    G[GitHub Actions] --> T[Backend Tests]
    G --> V[Frontend Build]
```

The frontend, API, and database run as separate Docker Compose services. A Docker volume preserves database records.

## Project Structure

```text
ServiceDesk/
  .github/workflows/ci.yml
  backend/
    tests/
    Dockerfile
    main.py
    requirements.txt
  frontend/
    src/
    Dockerfile
    index.html
    package.json
  docs/screenshots/
  .env.example
  .gitignore
  compose.yaml
  SECURITY-UPDATE.md
  README.md
```

## Getting Started

Prerequisites: Git, Docker, and Docker Compose.

```bash
git clone https://github.com/secondwind92/ServiceDesk.git
cd ServiceDesk
```

Copy `.env.example` to `.env` (PowerShell: `Copy-Item .env.example .env`; Linux/macOS: `cp .env.example .env`). Configure unique administrator and database passwords and a JWT secret. Never commit `.env`.

```bash
docker compose up --build -d
```

| Service | URL |
|---|---|
| Web application | http://localhost:3000 |
| REST API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |

Sign in as `admin` using the password configured at initial setup.

To stop the services while preserving the database volume:

```bash
docker compose down
```

## Automated Testing

Five baseline tests cover protected endpoints, OpenAPI schema availability, credential stamp changes, login rate limiting, and employee permission restrictions.

```bash
docker compose exec -e DATABASE_URL=sqlite:// -e JWT_SECRET=testing-only-secret-not-for-production-1234567890 api python -m pytest tests -v
```

All five tests passed locally for the initial release. GitHub Actions runs backend tests and a frontend production build on pushes and pull requests. The initial main branch and v1.0.0 tag passed CI.

## Data and Security

Back up PostgreSQL before upgrades. Demo generation adds fictional records to the current database; use a separate installation if isolation is needed. Do not remove Docker volumes unless you intend to delete stored data.

ServiceDesk is intended for local development and portfolio demonstration, not production deployment. Baseline security controls are implemented, but comprehensive security and integration testing remain outstanding. SLA alerts are computed on request rather than delivered by a background notification service.

## Future Improvements

- Alembic migrations and comprehensive audit logging
- Background SLA escalation and notifications
- File attachment management
- Expanded integration and end-to-end testing
- Production deployment configuration

## Release

Version: **v1.0.0** — [Releases](https://github.com/secondwind92/ServiceDesk/releases)

## Author

**Len Springs** — Software Engineering | Full-Stack Development | Information Technology

[GitHub](https://github.com/secondwind92)
