![Python](https://img.shields.io/badge/python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-green)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-database-blue)
![Docker](https://img.shields.io/badge/Docker-containerized-blue)

# IoT Telemetry Platform (Backend + Analytics + Dashboard)

## Overview

This project is a **full backend system for an IoT telemetry platform**, extended with analytics, background processing, and a live dashboard.

It demonstrates how devices can securely send telemetry data, how that data is processed and aggregated, and how it can be visualized in real time.

The system focuses on **backend engineering, data processing, and system design**, rather than complex frontend frameworks.

---

## Program Screenshots

FastAPI:
![FastAPI](images/FastAPI.jpg)

Dashboard Login:
![Dashboard](images/Login.jpg)

Dashboard Visualization:
![Dashboard](images/Graph.jpg)

---

## Key Features

### 🔐 Authentication & Security

* JWT-based user authentication
* Device authentication using API keys
* Ownership-based access control

---

### 📡 Telemetry Ingestion

* Devices send telemetry via REST API
* Supports multiple metric types (temperature, humidity, battery, etc.)
* Timestamped data stored in PostgreSQL

---

### 📊 Time-Series Analytics

* Dynamic time bucketing (e.g. 5-minute intervals)
* Aggregations per metric:

  * average
  * min / max
  * count
* Gap filling for missing data
* Pagination support

---

### 📈 Live Dashboard

* HTML + Chart.js frontend
* Multi-metric visualization
* Auto-refresh (real-time feel)
* Correct handling of missing data (no fake zeros)

---

### ⚙️ Background Workers

* APScheduler-based background jobs
* Automated telemetry cleanup (retention policy)
* Efficient bulk deletion queries

---

## Architecture

```
API Layer (FastAPI)
│
├── Auth (JWT + API keys)
├── Devices
├── Telemetry
└── Analytics
│
↓
Business Logic
│
├── Ownership validation
├── Time-series aggregation
├── Gap filling
└── Retention logic
│
↓
Workers
│
└── Cleanup scheduler
│
↓
Database (PostgreSQL + SQLAlchemy)
│
↓
Frontend (HTML + Chart.js dashboard)
```

---

## System Architecture

```mermaid
flowchart LR

Device[IoT Device Simulator]
API[FastAPI API Server]
Auth[JWT + API Key Auth]
Telemetry[Telemetry Processing]
Stats[Time-Series Analytics]
Worker[Background Worker]
DB[(PostgreSQL)]
Dashboard[Dashboard UI]

Device -->|Telemetry| API
API --> Auth
Auth --> Telemetry
Telemetry --> DB
Telemetry --> Stats
Stats --> Dashboard
Worker --> DB
```

---

## Data Flow

1. User registers and logs in (JWT)
2. User creates a device
3. Device receives an API key
4. Device sends telemetry data
5. Data is stored in PostgreSQL
6. Analytics endpoint aggregates time-series data
7. Dashboard visualizes results
8. Background worker enforces retention policy

---

## API Highlights

### Authentication

POST /auth/login

---

### User

POST /users

GET /users/me

---

### Devices

POST /devices

GET /devices

---

### Telemetry

GET /devices/{device_id}/telemetry

POST /devices/{device_id}/telemetry

---

### Time-Series Analytics

GET /devices/{device_id}/stats/timeseries/grouped

Supports:

* time window (`minutes`)
* bucket size (`bucket`)
* pagination (`limit`, `offset`)
* gap-filled results

---

## Dashboard

Access the dashboard:

http://localhost:8000/static/dashboard.html

Features:

* device selection
* real-time chart
* multi-metric visualization
* auto-refresh
* gap-aware rendering

---

## Running the Project

### Requirements

* Python
* Docker

---

### Setup

1. Clone the repository
2. Create environment configuration

cp .env.example .env

3. 1. Create a virtual environment (.venv)

3. 2. Install dependencies

pip install -r requirements.txt

4. Start the database

docker compose up -d

5. Run the API

uvicorn app.main:app --reload

6. Open API documentation

In your web browser at: http://127.0.0.1:8000/docs

---

### API Docs

http://127.0.0.1:8000/docs

---

## Simulated Device

Includes a device simulator that continuously sends telemetry data for realistic testing in `/simulator/device_simulator.py`.

---

## Key Engineering Concepts

* REST API design (FastAPI)
* JWT authentication
* API key-based device security
* relational database modelling
* time-series data processing
* aggregation & bucketing
* gap filling
* background job scheduling
* separation of concerns

---

## Future Improvements

* device status worker (online/offline tracking)
* caching analytics results
* role-based access control
* WebSocket real-time updates
* distributed ingestion (message queues)

---

## Author

Michal Chojka

Backend system built as a portfolio project demonstrating real-world backend architecture, data processing, and system design.
