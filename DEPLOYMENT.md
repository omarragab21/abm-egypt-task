# Deployment Guide

## Prerequisites

- Python 3.7+
- PostgreSQL 12+
- RabbitMQ 3.8+
- Docker (optional, for containerized deployment)
- Kubernetes (optional, for orchestration)

## Quick Deployment

### 1. Database Setup

```bash
# Create database
createdb recaptcha_db

# Run schema
psql recaptcha_db < system_design/DATABASE_SCHEMA.sql
```

### 2. RabbitMQ Setup

```bash
# Install RabbitMQ
# macOS: brew install rabbitmq
# Ubuntu: apt-get install rabbitmq-server

# Start RabbitMQ
rabbitmq-server

# Configure queues (see system_design/RABBITMQ_CONFIG.md)
```

### 3. API Server Deployment

```bash
# Install dependencies
pip install -r requirements.txt

# Start API server
python api_server.py

# Or with uvicorn
uvicorn api_server:app --host 0.0.0.0 --port 8000
```

### 4. Worker Deployment

```bash
# Start worker (implement worker_node.py)
python worker_node.py
```

## Docker Deployment

### Docker Compose

See `docker-compose.yml` for complete setup.

## Kubernetes Deployment

### ConfigMaps and Secrets

Create Kubernetes resources for:
- Database credentials
- RabbitMQ credentials
- API keys

### Deployments

- API deployment (3 replicas)
- Worker deployment (auto-scaling)
- Database stateful set
- RabbitMQ stateful set

## Monitoring Setup

1. Deploy Prometheus
2. Deploy Grafana
3. Deploy ELK Stack
4. Configure alerting rules

See `system_design/MONITORING_SETUP.md` for details.
