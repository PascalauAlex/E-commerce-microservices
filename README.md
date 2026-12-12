# E-commerce Microservices (event-driven demo)

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![RabbitMQ](https://img.shields.io/badge/RabbitMQ-3-FF6600?logo=rabbitmq&logoColor=white)
![Docker Compose](https://img.shields.io/badge/Docker%20Compose-2496ED?logo=docker&logoColor=white)
![uv](https://img.shields.io/badge/uv-package%20manager-DE5FE9)
![Status](https://img.shields.io/badge/status-learning%20project-lightgrey)

A small learning project that explores **asynchronous communication between microservices** through **RabbitMQ**.
An HTTP API (FastAPI) receives an order and publishes it as an event; two background workers consume events from the queue and log them.

> This is a demo / learning project, not a production e-commerce system. There is no database, no authentication, no real e-mail sending and no tests yet.

---

## Architecture

```mermaid
flowchart LR
    client([Client]) -- "POST /order" --> api

    subgraph compose [docker compose]
        api["ecommerce_app<br/>FastAPI + aio-pika<br/>:8000"]
        mq[("RabbitMQ<br/>queue_romania<br/>(durable)")]
        email["email_service<br/>pika consumer"]
        audit["audit_service<br/>pika consumer"]

        api -- "publish JSON event<br/>(default exchange)" --> mq
        mq -- consume --> email
        mq -- consume --> audit
    end
```

| Service | Stack | Role |
|---|---|---|
| `ecommerce_app` | FastAPI, `aio-pika` (async) | Exposes `POST /order`, publishes an `{order_id, total_price}` event to `queue_romania` |
| `email_service` | `pika` | Consumes events from `queue_romania` and prints them (placeholder for sending e-mails) |
| `audit_service` | `pika` | Consumes events from `queue_romania` and prints them (placeholder for an audit log) |
| `rabbitmq` | `rabbitmq:3-management` | Message broker + management UI |

The queue name is built from a *region* (`queue_<region>`); currently every service is hard-coded to the `romania` region.

---

## What is implemented

- **Event producer** (`ecommerce_app/src/ecommerce_app/producer/event_producer.py`)
  - async connection to RabbitMQ with `aio-pika`
  - **retry on connect** (4 attempts, 5 s delay between attempts)
  - declares a **durable** queue and publishes JSON messages (`content_type: application/json`)
  - `cleanup()` closes the connection
- **FastAPI integration** (`ecommerce_app/src/ecommerce_app/app.py`)
  - the producer is injected as a dependency with `scope="lifespan"`, so one connection is reused across requests and closed on shutdown
  - if RabbitMQ can't be reached, the app falls back to an "empty" producer instead of crashing
- **Consumers** (`email_service`, `audit_service`) built on `pika`, declaring the same durable queue and printing every received event with a timestamp
- **Configuration from environment variables**: `RABBITMQ_HOST`, `RABBITMQ_DEFAULT_USER`, `RABBITMQ_DEFAULT_PASS`
- **Docker setup**: one `Dockerfile` per service (`python:3.14-slim` + `uv`), plus a `docker-compose.yaml` that starts the services only after the RabbitMQ healthcheck passes

---

## Project structure

```
.
├── docker-compose.yaml
├── ecommerce_app/              # FastAPI producer
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── uv.lock
│   └── src/ecommerce_app/
│       ├── app.py
│       └── producer/event_producer.py
├── email_service/              # consumer
│   ├── Dockerfile
│   ├── pyproject.toml
│   └── src/email_service/
│       ├── EmailService.py
│       └── consumer/event_consumer.py
└── audit_service/              # consumer
    ├── Dockerfile
    ├── pyproject.toml
    └── src/audit_service/
        ├── AuditService.py
        └── event_consumer/consumer.py
```

Each service is an independent Python project managed with [uv](https://docs.astral.sh/uv/).

---

## Getting started

### Requirements

- Docker + Docker Compose
- (optional, for local development) Python 3.14 and `uv`

### Run with Docker Compose

> `email_service` and `audit_service` Dockerfiles copy a `uv.lock` file that is not committed yet. Generate it once before building:
>
> ```bash
> (cd email_service && uv lock) && (cd audit_service && uv lock)
> ```

```bash
docker compose up --build
```

| What | URL |
|---|---|
| API (Swagger UI) | http://localhost:8000/docs |
| RabbitMQ management UI | http://localhost:15672 (user `test` / password `test`) |

### Send an order

The parameters are sent as **query parameters**:

```bash
curl -X POST "http://localhost:8000/order?order_id=1&total_price=99.90"
```

Response:

```
Order was sent successfully!
```

In the logs of one of the consumers you should see something like:

```
email_service  |  [2026-12-12 18:00:00.000000] Received {'order_id': 1, 'total_price': 99.9}
```

---

## Known limitations

Being honest about the current state of the code:

- **Competing consumers, not fan-out.** `email_service` and `audit_service` read from the *same* queue, so RabbitMQ delivers each message to **only one** of them (round-robin). For both services to receive every order, a `fanout` exchange with one queue per service would be needed.
- **Consumers only log.** No e-mail is sent and nothing is persisted; both services print the event to stdout.
- **`auto_ack=True`** on consumers: a message is considered delivered as soon as it is received, so it is lost if processing fails.
- **Silent success without a broker.** If the API falls back to the empty producer, `POST /order` still returns `200 "Order was sent successfully!"` even though no event was published.
- **No retry in the consumers.** Unlike the producer, the consumers try to connect only once (in Docker Compose they wait for the RabbitMQ healthcheck).
- **Ports 8001 / 8002** are exposed in `docker-compose.yaml`, but the two consumers don't run an HTTP server.
- **Credentials** (`test` / `test`) are hard-coded in `docker-compose.yaml` — fine for local development only.
- No input validation beyond FastAPI types, no database, no authentication, no tests, no CI.

## Possible next steps

- [ ] Fanout exchange with a dedicated queue per consumer
- [ ] Manual acknowledgements + dead-letter queue
- [ ] Retry logic in the consumers
- [ ] Request body model (Pydantic) for `/order` instead of query params
- [ ] Return an error when the event could not be published
- [ ] Actually send e-mails / persist audit records
- [ ] Credentials via `.env` file
- [ ] Tests and a CI pipeline

---

## Author

**Alexandru-Marian Pascalau**
