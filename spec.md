# Assignment 6 – Dockerization of Full-Stack Backend System

## 1. Project Overview

This project is a backend system built using FastAPI with background processing using Celery, Redis as a broker/cache, PostgreSQL as a database, and additional monitoring tools such as Flower, pgAdmin, and Redis Commander.

The system is fully containerized using Docker and orchestrated using Docker Compose to simulate a production-like microservice architecture.

---

## 2. System Architecture

The system consists of the following services:

- **app** – FastAPI application (main backend service)
- **celery** – background worker for asynchronous tasks
- **redis** – message broker and cache storage
- **flower** – monitoring tool for Celery tasks
- **postgres** – relational database system
- **pgadmin** – database management UI
- **redis-commander** – Redis UI for debugging and cache inspection

All services communicate through a shared Docker network.

---

## 3. Dockerization (Dockerfile)

The application is containerized using a lightweight Python base image:

- `python:3.11-slim` is used to reduce image size
- `--no-cache-dir` is used during pip installation to minimize image layers
- Environment variables are configured for production-like execution
- Application is run using Uvicorn inside the container

### Optimization techniques used:
- Minimal base image (slim version)
- Dependency caching optimization (requirements.txt first layer)
- Avoiding unnecessary system packages
- Clean separation of build and runtime environment

---

## 4. Docker Compose Design

Docker Compose is used to orchestrate all services.

Key features:
- Each service runs in its own isolated container
- `depends_on` ensures correct startup order
- Shared Docker network allows inter-service communication using service names
- Services communicate using internal DNS (e.g., `redis`, `postgres`)

---

## 5. Database Persistence Strategy (IMPORTANT)

PostgreSQL is used as a stateful component of the system, and its data must persist across container restarts and rebuilds.

In Docker, container filesystems are ephemeral, meaning that any data stored inside a container is lost when the container is removed. To solve this, persistence is ensured using one of the following approaches:

### Option 1: Docker Volume (Development approach)
A Docker volume can be attached to the PostgreSQL container to persist data in `/var/lib/postgresql/data`. This ensures that database data remains available even after container restarts.

### Option 2: External PostgreSQL Service (Production-like approach)
In this project, PostgreSQL is treated as an external or independently managed service. This reflects real-world production systems where databases are hosted separately (e.g., cloud databases like AWS RDS).

This approach provides:
- Separation of concerns (stateless application vs stateful database)
- Independent lifecycle management of database and application
- Easier scaling and maintenance
- Improved reliability and backup strategies

Therefore, using PostgreSQL as an external service aligns the architecture with production-grade system design principles.

---

## 6. Background Task System (Celery + Redis)

Celery is used for asynchronous task processing such as:
- Sending emails
- Background processing tasks
- Queue-based task execution

Redis is used as:
- Message broker (task queue)
- Optional caching layer

Flower is used to monitor:
- Active tasks
- Worker status
- Task history

---

## 7. Monitoring and Debugging Tools

### pgAdmin
Used for database visualization and SQL management.

### Redis Commander
Used to inspect Redis keys and queues in real time.

### Flower
Used to monitor Celery workers and task execution flow.

---

## 8. Networking in Docker Compose

All services are connected through a custom Docker bridge network.

This allows containers to communicate using service names instead of IP addresses.

Example:
- `redis:6379` instead of localhost or IP address
- `postgres:5432` instead of external connection

This is possible because Docker provides built-in DNS resolution inside user-defined networks.

---

## 9. Testing Strategy

The system was tested using:

- FastAPI endpoint testing via browser and curl
- Redis connectivity check (`PING`)
- Celery task execution logs
- Flower UI monitoring (`http://localhost:5555`)
- Redis Commander UI (`http://localhost:8081`)
- pgAdmin database connection verification

---

## 10. Conclusion

The project demonstrates a full containerized backend system using modern backend architecture principles:

- Microservice-style separation of services
- Asynchronous task processing
- Persistent database storage strategy
- Real-time monitoring tools
- Docker Compose orchestration

The final system behaves similarly to a production-ready backend deployment environment.