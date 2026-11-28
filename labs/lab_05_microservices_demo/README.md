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
