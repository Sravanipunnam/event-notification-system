

---

# 📢 Event-Driven Notification System

A production-ready backend system built using **Event-Driven Architecture (EDA)** with **RabbitMQ**, **FastAPI**, **PostgreSQL**, and **Docker Compose**.

This system demonstrates asynchronous communication between services using a message broker, reliable event processing with controlled retries, and dead-letter queue handling for fault tolerance.

---

## 🚀 Architecture Overview

### 🔹 High-Level Flow

```
Client → FastAPI (Publisher)
           ↓
     RabbitMQ Exchange
           ↓
     Main Queue
           ↓
     Consumer Service
           ↓
     PostgreSQL
```

### 🔹 Failure Handling Flow

```
Consumer Failure
    ↓
Retry (max 3 attempts using message headers)
    ↓
Dead Letter Queue (DLQ)
```

---

## 🏗 System Components

| Service          | Technology     | Responsibility                     |
| ---------------- | -------------- | ---------------------------------- |
| Backend API      | FastAPI        | Publishes events asynchronously    |
| Message Broker   | RabbitMQ       | Event routing & queueing           |
| Consumer Service | Python         | Processes events & handles retries |
| Database         | PostgreSQL     | Stores processed events            |
| Orchestration    | Docker Compose | Container management               |

---

## 🎯 Features Implemented

### ✅ Asynchronous Event Publishing

* `POST /api/events`
* Returns `202 Accepted`
* Does NOT block waiting for processing

### ✅ RabbitMQ Integration

* Direct exchange: `notification_exchange`
* Durable queue: `notification_events`
* Persistent messages

### ✅ Controlled Retry Logic

* Retry tracked via `retry_count` header
* Maximum 3 attempts
* Prevents infinite reprocessing loops

### ✅ Dead Letter Queue (DLQ)

* Failed messages after 3 retries
* Moved using `basic_nack(requeue=False)`
* Ensures fault isolation

### ✅ Idempotent Consumer

* Uses `ON CONFLICT (event_id) DO NOTHING`
* Prevents duplicate inserts

### ✅ Dockerized Setup

* All services containerized
* Fully reproducible environment

### ✅ Automated Unit Tests

* API validation tests
* Consumer success path tests
* Retry logic tests
* DLQ handling tests

---

# 📂 Project Structure

```
event-notification-system/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── publisher.py
│   │   ├── schemas.py
│   │   └── tests/
│   └── Dockerfile
│
├── consumer/
│   ├── consumer.py
│   ├── db.py
│   ├── tests/
│   └── Dockerfile
│
├── db/
│   └── init.sql
│
├── docker-compose.yml
├── .env.example
└── README.md
```

---

# ⚙️ Setup Instructions

## 1️⃣ Clone Repository

```bash
git clone <your-repo-url>
cd event-notification-system
```

---

## 2️⃣ Create Environment File

Create `.env` from example:

```bash
cp .env.example .env
```

Example `.env`:

```env
DB_NAME=notification_db
DB_USER=notiuser
DB_PASSWORD=notipassword
DB_HOST=db

RABBITMQ_USER=guest
RABBITMQ_PASSWORD=guest
RABBITMQ_HOST=rabbitmq
```

---

## 3️⃣ Build & Run

```bash
docker-compose down -v
docker-compose up --build
```

Services available at:

* API → [http://localhost:8000](http://localhost:8000)
* RabbitMQ UI → [http://localhost:15672](http://localhost:15672)
  Login: `guest / guest`

---

# 📡 API Documentation

## 🔹 Publish Event

**Endpoint**

```
POST /api/events
```

**Request Body**

```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "event_type": "user_registered",
  "message": "Welcome!",
  "payload": {
    "username": "john"
  }
}
```

**Response**

```
202 Accepted
```

```json
{
  "status": "Event published"
}
```

---

# 🧪 Running Tests

### Backend Tests

```bash
docker-compose exec backend pytest
```

### Consumer Tests

```bash
docker-compose exec consumer pytest
```

Expected:

```
All tests passed
```

---

# 🧠 Design Decisions

## Why Event-Driven Architecture?

* Loose coupling between services
* Improved scalability
* Fault isolation
* Non-blocking API behavior

## Why RabbitMQ?

* Reliable delivery guarantees
* Durable queues
* Dead-letter support
* Simple local Docker integration

## Why Manual Retry Using Headers?

* Deterministic retry tracking
* Prevents infinite requeue loops
* Easier testing
* No reliance on broker plugins

## Why Idempotency?

Using:

```sql
ON CONFLICT (event_id) DO NOTHING
```

ensures:

* Duplicate messages do not corrupt database
* Safe at-least-once delivery

---

# 🔐 Reliability Guarantees

| Feature                       | Status |
| ----------------------------- | ------ |
| At-least-once delivery        | ✅      |
| Controlled retry (3 attempts) | ✅      |
| Dead-letter isolation         | ✅      |
| Idempotent writes             | ✅      |
| Persistent messages           | ✅      |
| Durable queues                | ✅      |

---

# 📊 Example Logs

Successful flow:

```
[CONSUMER] Processing event ...
[CONSUMER] Event stored successfully
```

Failure flow:

```
[RETRY] Attempt 1/3 ...
[RETRY] Attempt 2/3 ...
[RETRY] Attempt 3/3 ...
[ERROR] Max retries exceeded. Moving to DLQ
```

---

# 🏆 Key Learning Outcomes

* Event-driven system design
* Message broker integration
* Retry strategy implementation
* Dead-letter queue handling
* Dockerized microservice orchestration
* Writing isolated unit tests with mocks
* Debugging distributed systems issues

---

# 📌 Future Improvements

* Exponential backoff retry strategy
* Structured logging (JSON logs)
* Prometheus monitoring
* CI/CD pipeline
* Integration tests
* Kubernetes deployment

---

# 👩‍💻 Author

Sravani Punnam
Backend Developer | Distributed Systems Enthusiast

---
