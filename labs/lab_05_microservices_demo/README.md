# Lab 05: Full Microservices Architecture

**File Location:** `labs/lab_05_microservices_demo/README.md`

## Overview

Complete microservices ecosystem with API Gateway, multiple services, databases, message queues, and distributed tracing.

## Architecture

```
Internet → API Gateway → [User Service, Order Service, Notification Service]
                      ↓
    [PostgreSQL, Redis, MongoDB] ← [RabbitMQ, Kafka]
                      ↓
         [Jaeger Tracing, Prometheus Monitoring]
```

## Services

- **API Gateway**: Nginx reverse proxy with rate limiting (`limit_req`/`limit_conn`) and a token-presence check on `/api/users`
- **User Service**: Python/Flask - User management
- **Order Service**: Go - Order processing
- **Notification Service**: Node.js - Email/SMS notifications
- **Databases**: PostgreSQL, Redis, MongoDB
- **Message Queue**: RabbitMQ + Kafka
- **Mail**: Mailpit catches the notification service's emails
- **Monitoring**: Jaeger, Zipkin, Prometheus

## Quick Start

```bash
# Start all services
docker-compose up -d

# Scale services
docker-compose up -d --scale user-service=3 --scale order-service=2

# Test endpoints
curl http://localhost/health
curl http://localhost/api/orders

# Register, log in, and fetch the user (the gateway requires a token on /api/users)
curl -X POST http://localhost/api/auth/register -H 'Content-Type: application/json' \
  -d '{"username":"alice","email":"alice@example.com","password":"Passw0rd!"}'
TOKEN=$(curl -s -X POST http://localhost/api/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"alice@example.com","password":"Passw0rd!"}' | python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])')
curl -H "Authorization: Bearer $TOKEN" http://localhost/api/users/me

# Send an email notification, then list the user's notifications
curl -X POST http://localhost/api/notifications -H 'Content-Type: application/json' \
  -d '{"userId":1,"type":"info","title":"Hi","message":"Hello","channel":"email","metadata":{"email":"alice@example.com"}}'
curl http://localhost/api/notifications/1
```

The email shows up in Mailpit at http://localhost:8025.

### Demo accounts

On start-up the user service creates two **demo-only** accounts (if their
emails are free), from passwords set in `docker-compose.yml`:

| Email | Username | Role | Password (demo only) |
| --- | --- | --- | --- |
| admin@dockversehub.com | admin | admin | `admin-demo-password` |
| user@dockversehub.com | testuser | user | `user-demo-password` |

These passwords are public; never reuse them. In `docker-compose.prod.yml`
only the admin account is seeded, and its password must come from
`SEED_ADMIN_PASSWORD` in your env file (see `.env.prod.example`).

The stack takes a minute or two to come up: services start only after the
databases and brokers they depend on report healthy.

## Service Endpoints

- **API Gateway**: http://localhost (port 80)
- **User Service**: http://localhost/api/auth/register, http://localhost/api/auth/login, http://localhost/api/users/me, http://localhost/api/users/{id}
- **Order Service**: http://localhost/api/orders
- **Notification Service**: http://localhost/api/notifications (POST), http://localhost/api/notifications/{userId}
- **Jaeger UI**: http://localhost:16686
- **RabbitMQ Management**: http://localhost:15672 (guest / guest)
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin / admin)
- **Mailpit**: http://localhost:8025

## Networks

- `backend` is an internal network: the services, databases and brokers on it
  have no route to or from the host.
- `frontend` connects the API gateway (port 80) to the host.
- `management` is a non-internal network for the UIs above (RabbitMQ, Jaeger,
  Prometheus, Grafana, Mailpit), so their published ports are reachable.

## Observability

- **Metrics**: every service serves Prometheus metrics on `/metrics`
  (`http_requests_total`, `http_request_duration_seconds`, plus runtime
  metrics). Exporters cover the gateway (nginx `stub_status`), both
  PostgreSQL databases and Redis; RabbitMQ uses its built-in plugin. All
  targets are listed at http://localhost:9090/targets. Grafana has Prometheus
  provisioned as its default data source.
- **Tracing**: the gateway (nginx `ngx_otel_module`, from the official
  `nginx:*-alpine-otel` image) starts a trace for each API request and passes
  the W3C `traceparent` header on, and the user, order and notification
  services (OpenTelemetry SDK, OTLP to `http://jaeger:4318`) add their spans to
  the same trace. Make a request through the gateway, then open
  http://localhost:16686 and pick `api-gateway`, or use Grafana Explore with
  the provisioned **Jaeger** data source. Jaeger is pinned to 2.20 because
  2.21 removed the HTTP endpoints Grafana's Jaeger data source searches with.
- **Kafka topics** are created by the one-shot `kafka-init` job before the
  notification service starts.

## Production Compose File

`docker-compose.prod.yml` runs the same stack with resource limits, restart
policies and persistent volumes. Passwords, the JWT secret and the SMTP relay
come from an env file:

```bash
cp .env.prod.example .env.prod   # edit every value; .env.prod is git-ignored
docker compose -f docker-compose.prod.yml --env-file .env.prod up -d --build
```

To try it without a mail relay, set `SMTP_HOST=mailpit`, `SMTP_PORT=1025` and
`SMTP_REQUIRE_TLS=false`, and add `--profile mailpit`. RabbitMQ's management
login is `admin` with `RABBITMQ_PASSWORD`; Grafana's is `admin` with
`GRAFANA_PASSWORD`.

## Key Features

- **Service Discovery**: Automatic service registration
- **Load Balancing**: Multiple instances per service
- **Circuit Breaker**: Fault tolerance patterns
- **Distributed Tracing**: Request flow monitoring
- **Event-Driven**: Async communication via message queues
- **Database Per Service**: Data isolation
- **API Versioning**: Backward compatibility
- **Health Checks**: Service health monitoring

## Microservices Patterns

- API Gateway pattern
- Database per service
- Event sourcing
- CQRS (Command Query Responsibility Segregation)
- Circuit breaker
- Bulkhead isolation
