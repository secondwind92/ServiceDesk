# \# ServiceDesk

# 

# !\[Version](https://img.shields.io/badge/version-1.0.0-blue)

# !\[CI](https://github.com/secondwind92/ServiceDesk/actions/workflows/ci.yml/badge.svg)

# !\[Python](https://img.shields.io/badge/Python-3.12-3776AB)

# !\[React](https://img.shields.io/badge/React-61DAFB)

# !\[TypeScript](https://img.shields.io/badge/TypeScript-3178C6)

# !\[PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1)

# !\[Docker](https://img.shields.io/badge/Docker-2496ED)

# 

# \## Overview

# 

# ServiceDesk is a full-stack IT Service Management (ITSM) platform designed to centralize IT operations, streamline service requests, manage incidents, track organizational assets, and monitor service-level agreements.

# 

# Inspired by enterprise IT service management workflows, ServiceDesk combines a modern web interface with a Python REST API, relational database, role-based authentication, and containerized deployment.

# 

# The project demonstrates practical software engineering skills across frontend development, backend architecture, database management, application security, automated testing, and continuous integration.

# 

# \## Features

# 

# \### IT Service Management

# 

# \- Ticket management

# \- Incident management

# \- Service request management

# \- Problem management

# \- Change management

# \- Department management

# \- IT asset management

# \- Knowledge base

# 

# \### SLA Management

# 

# \- Configurable resolution targets

# \- Priority-based service-level agreements

# \- Overdue ticket monitoring

# \- SLA dashboard

# \- Overdue alerts

# 

# \### Reporting and Analytics

# 

# \- Ticket status dashboards

# \- Workload analytics

# \- Priority distribution

# \- CSV report exports

# \- Global search

# 

# \### Security and Administration

# 

# \- JWT authentication

# \- Argon2 password hashing

# \- Role-based access control

# \- Administrator, technician, and employee roles

# \- Login rate limiting

# \- Password management

# \- Credential-based session invalidation

# \- Environment-based configuration

# \- Protected API endpoints

# 

# \### Demonstration Environment

# 

# An administrator-controlled demonstration generator provides:

# 

# \- 150 sample tickets

# \- 100 sample assets

# \- 25 knowledge base articles

# 

# Demo records are fictional and intended for evaluating application functionality.

# 

# \## Technology Stack

# 

# | Layer | Technology |

# |---|---|

# | Frontend | React, TypeScript, Vite, CSS |

# | Backend | Python 3.12, FastAPI |

# | Database | PostgreSQL 16 |

# | ORM | SQLAlchemy |

# | Authentication | JWT |

# | Password Hashing | Argon2 |

# | API Documentation | OpenAPI, Swagger UI |

# | Containerization | Docker, Docker Compose |

# | Testing | Pytest, HTTPX |

# | Continuous Integration | GitHub Actions |

# | Version Control | Git, GitHub |

# 

# \## System Architecture

# 

# ```mermaid

# flowchart TD

# &#x20;   U\[Web Browser]

# &#x20;   F\[React and TypeScript Frontend]

# &#x20;   A\[FastAPI REST API]

# &#x20;   S\[Authentication and Authorization]

# &#x20;   B\[ITSM Business Logic]

# &#x20;   O\[SQLAlchemy ORM]

# &#x20;   D\[(PostgreSQL Database)]

# &#x20;   G\[GitHub Actions]

# &#x20;   T\[Automated API Tests]

# &#x20;   V\[Frontend Build]

# 

# &#x20;   U --> F

# &#x20;   F -->|HTTP / JSON| A

# &#x20;   A --> S

# &#x20;   S --> B

# &#x20;   B --> O

# &#x20;   O --> D

# &#x20;   G --> T

# &#x20;   G --> V

# ```

# 

# The frontend, backend, and database run as separate services managed by Docker Compose. PostgreSQL data is persisted using a Docker volume.

# 

# \## Project Structure

# 

# ```text

# ServiceDesk/

# ├── .github/

# │   └── workflows/

# │       └── ci.yml

# ├── backend/

# │   ├── tests/

# │   │   ├── test\_api.py

# │   │   └── test\_security.py

# │   ├── Dockerfile

# │   ├── main.py

# │   └── requirements.txt

# ├── frontend/

# │   ├── src/

# │   │   ├── main.tsx

# │   │   └── style.css

# │   ├── Dockerfile

# │   ├── index.html

# │   └── package.json

# ├── .env.example

# ├── .gitignore

# ├── compose.yaml

# ├── SECURITY-UPDATE.md

# └── README.md

# ```

# 

# \## Getting Started

# 

# \### Prerequisites

# 

# \- Git

# \- Docker

# \- Docker Compose

# 

# \### 1. Clone the Repository

# 

# ```bash

# git clone https://github.com/secondwind92/ServiceDesk.git

# cd ServiceDesk

# ```

# 

# \### 2. Configure Environment Variables

# 

# Copy `.env.example` to `.env`.

# 

# Windows PowerShell:

# 

# ```powershell

# Copy-Item .env.example .env

# ```

# 

# Linux or macOS:

# 

# ```bash

# cp .env.example .env

# ```

# 

# Configure the administrator password, PostgreSQL password, JWT secret, and other required environment variables.

# 

# Use unique credentials. Never commit the `.env` file.

# 

# \### 3. Start the Application

# 

# ```bash

# docker compose up --build -d

# ```

# 

# \### 4. Access ServiceDesk

# 

# | Service | URL |

# |---|---|

# | Web Application | http://localhost:3000 |

# | REST API | http://localhost:8000 |

# | Swagger Documentation | http://localhost:8000/docs |

# | Health Check | http://localhost:8000/health |

# 

# Sign in using the administrator account and password configured during initial setup.

# 

# \### 5. Stop the Application

# 

# ```bash

# docker compose down

# ```

# 

# The database volume is preserved during a normal shutdown.

# 

# \## Automated Testing

# 

# The backend includes five baseline automated tests covering:

# 

# \- Protected API endpoints

# \- OpenAPI schema availability

# \- Credential stamp invalidation after password changes

# \- Login rate limiting

# \- Employee permission restrictions

# 

# Run the tests inside the backend container:

# 

# ```bash

# docker compose exec -e DATABASE\_URL=sqlite:// -e JWT\_SECRET=testing-only-secret-not-for-production-1234567890 api python -m pytest tests -v

# ```

# 

# The initial release successfully passed all five local automated tests.

# 

# \## Continuous Integration

# 

# GitHub Actions automatically validates the application on pushes and pull requests.

# 

# The CI pipeline performs:

# 

# \- Python dependency installation

# \- Automated backend testing

# \- Node.js dependency installation

# \- Frontend production build

# 

# The initial main branch and v1.0.0 tag both passed continuous integration.

# 

# \## Data Persistence

# 

# PostgreSQL provides persistent relational storage for application records.

# 

# Database backups should be created before upgrades or schema changes.

# 

# Do not remove Docker volumes unless permanent deletion of application data is intended.

# 

# \## Security Considerations

# 

# ServiceDesk implements baseline application security controls, including authentication, authorization, password hashing, login rate limiting, and environment-based secret management.

# 

# The application is intended for local development and portfolio demonstration. It has not undergone a comprehensive production security audit.

# 

# \## Future Improvements

# 

# \- Alembic database migrations

# \- Comprehensive audit logging

# \- Automated SLA escalations

# \- File attachment management

# \- Expanded integration and end-to-end testing

# \- Production deployment configuration

# \- Background notification processing

# \- Expanded analytics and reporting

# 

# \## Release

# 

# Current version: \*\*v1.0.0\*\*

# 

# \[View releases](https://github.com/secondwind92/ServiceDesk/releases)

# 

# \## Author

# 

# \*\*Len Springs\*\*

# 

# Software Engineering | Full-Stack Development | Information Technology

# 

# \[GitHub](https://github.com/secondwind92)

# 

# \---

# 

# ServiceDesk is an independent software engineering portfolio project demonstrating enterprise IT service management concepts and modern full-stack development practices.

