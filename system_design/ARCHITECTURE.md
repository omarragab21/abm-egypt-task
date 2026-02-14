# System Architecture Design

## Overview

This document describes the comprehensive architecture for the reCAPTCHA v3 Solving System, including message queue distribution, worker scaling, database design, monitoring, and failover mechanisms.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           CLIENT LAYER                                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                   │
│  │   Web App    │  │  Mobile App  │  │  API Client  │                   │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘                   │
└─────────┼──────────────────┼──────────────────┼─────────────────────────┘
          │                  │                  │
          └──────────────────┼──────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         API GATEWAY LAYER                                │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │                    FastAPI Load Balancer                      │      │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐             │      │
│  │  │ API Node 1 │  │ API Node 2 │  │ API Node N │             │      │
│  │  └────────────┘  └────────────┘  └────────────┘             │      │
│  └──────────────────────────────────────────────────────────────┘      │
│                              │                                            │
│                              ▼                                            │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │              Task Creation & Status Endpoints                │      │
│  │  POST /recaptcha/in  →  Create Task                         │      │
│  │  POST /recaptcha/res  →  Get Result                         │      │
│  │  GET  /health        →  Health Check                       │      │
│  └──────────────────────────────────────────────────────────────┘      │
└──────────────────────────────┬───────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      MESSAGE QUEUE LAYER                                  │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │                    RabbitMQ Cluster                           │      │
│  │                                                               │      │
│  │  ┌─────────────────────────────────────────────────────┐    │      │
│  │  │              Exchange: recaptcha.tasks                │    │      │
│  │  └─────────────────────────────────────────────────────┘    │      │
│  │                                                               │      │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │      │
│  │  │ Queue:       │  │ Queue:       │  │ Queue:       │      │      │
│  │  │ high_priority│  │ normal_prio  │  │ low_priority  │      │      │
│  │  └──────────────┘  └──────────────┘  └──────────────┘      │      │
│  │                                                               │      │
│  │  ┌─────────────────────────────────────────────────────┐    │      │
│  │  │         Dead Letter Queue (DLQ)                      │    │      │
│  │  │         For failed tasks after max retries            │    │      │
│  │  └─────────────────────────────────────────────────────┘    │      │
│  └──────────────────────────────────────────────────────────────┘      │
└──────────────────────────────┬───────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        WORKER LAYER (Horizontal Scaling)                 │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │                    Worker Pool                                │      │
│  │                                                               │      │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │      │
│  │  │ Worker Node 1│  │ Worker Node 2│  │ Worker Node N│      │      │
│  │  │              │  │              │  │              │      │      │
│  │  │ ┌──────────┐ │  │ ┌──────────┐ │  │ ┌──────────┐ │      │      │
│  │  │ │Browser 1 │ │  │ │Browser 1 │ │  │ │Browser 1 │ │      │      │
│  │  │ │Browser 2 │ │  │ │Browser 2 │ │  │ │Browser 2 │ │      │      │
│  │  │ │Browser 3 │ │  │ │Browser 3 │ │  │ │Browser 3 │ │      │      │
│  │  │ └──────────┘ │  │ └──────────┘ │  │ └──────────┘ │      │      │
│  │  │              │  │              │  │              │      │      │
│  │  │ Stealth      │  │ Stealth      │  │ Stealth      │      │      │
│  │  │ Collector    │  │ Collector    │  │ Collector    │      │      │
│  │  └──────────────┘  └──────────────┘  └──────────────┘      │      │
│  │                                                               │      │
│  │  Auto-scaling based on queue depth and system load           │      │
│  └──────────────────────────────────────────────────────────────┘      │
└──────────────────────────────┬───────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         DATA LAYER                                       │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │                    SQL Database (PostgreSQL)                 │      │
│  │                                                               │      │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │      │
│  │  │   Primary    │  │   Replica 1  │  │   Replica 2  │      │      │
│  │  │  (Write)     │  │   (Read)     │  │   (Read)     │      │      │
│  │  └──────────────┘  └──────────────┘  └──────────────┘      │      │
│  │                                                               │      │
│  │  Tables:                                                      │      │
│  │  - tasks (task_id, status, url, created_at, etc.)           │      │
│  │  - results (task_id, token, score, success_text, etc.)     │      │
│  │  - workers (worker_id, status, last_heartbeat, etc.)       │      │
│  │  - metrics (timestamp, metric_type, value, etc.)           │      │
│  └──────────────────────────────────────────────────────────────┘      │
└──────────────────────────────┬───────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      MONITORING & OBSERVABILITY LAYER                    │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │                    Monitoring Stack                          │      │
│  │                                                               │      │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │      │
│  │  │ Prometheus   │  │   Grafana    │  │   ELK Stack  │      │      │
│  │  │ (Metrics)    │  │ (Dashboards) │  │  (Logging)   │      │      │
│  │  └──────────────┘  └──────────────┘  └──────────────┘      │      │
│  │                                                               │      │
│  │  Metrics Collected:                                          │      │
│  │  - System Health (CPU, Memory, Disk)                         │      │
│  │  - Current Load (Queue depth, Active workers)                │      │
│  │  - Error Logging (Error rates, Failed tasks)                │      │
│  │  - Performance (Task duration, Throughput)                  │      │
│  │  - Business Metrics (Success rate, Score distribution)     │      │
│  └──────────────────────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. API Gateway Layer

**Technology**: FastAPI with Load Balancer (Nginx/HAProxy)

**Responsibilities**:
- Accept HTTP requests from clients
- Create tasks and return TaskIDs
- Route requests to available API nodes
- Health check endpoints
- Rate limiting and authentication

**Scaling**: Horizontal scaling with multiple API nodes behind load balancer

### 2. Message Queue System (RabbitMQ)

**Architecture**:
- **Exchange**: `recaptcha.tasks` (Topic exchange)
- **Queues**:
  - `high_priority`: Urgent tasks (< 0.5s SLA)
  - `normal_priority`: Standard tasks (< 5s SLA)
  - `low_priority`: Batch tasks (< 30s SLA)
- **Dead Letter Queue**: Failed tasks after max retries

**Message Format**:
```json
{
  "task_id": "uuid",
  "url": "https://...",
  "min_score": 0.7,
  "max_retries": 3,
  "timeout": 60,
  "priority": "normal",
  "created_at": "2024-01-15T10:30:00Z"
}
```

**Features**:
- Message persistence
- Priority queues
- TTL (Time To Live) for messages
- Acknowledgment mechanism
- Cluster mode for high availability

### 3. Worker Node Architecture

**Horizontal Scaling Strategy**:
- Auto-scaling based on queue depth
- Minimum workers: 2
- Maximum workers: 50
- Scale up when queue depth > 100
- Scale down when queue depth < 10

**Worker Configuration**:
- Each worker runs 3-5 browser instances
- Stealth browser manager per worker
- Proxy rotation per task
- Health check every 30 seconds

**Worker Lifecycle**:
1. Worker starts → Registers with database
2. Consumes messages from RabbitMQ
3. Processes task → Updates database
4. Publishes result → Updates database
5. Sends heartbeat → Monitoring system

### 4. SQL Database (PostgreSQL)

**Schema Design**:

#### Tasks Table
```sql
CREATE TABLE tasks (
    task_id UUID PRIMARY KEY,
    status VARCHAR(20) NOT NULL, -- pending, processing, completed, failed
    url TEXT NOT NULL,
    min_score FLOAT,
    max_retries INT,
    timeout INT,
    priority VARCHAR(20),
    created_at TIMESTAMP DEFAULT NOW(),
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    worker_id VARCHAR(100),
    error_message TEXT,
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
);
```

#### Results Table
```sql
CREATE TABLE results (
    result_id SERIAL PRIMARY KEY,
    task_id UUID REFERENCES tasks(task_id),
    token TEXT,
    score FLOAT,
    success_text TEXT,
    has_token BOOLEAN,
    token_length INT,
    duration FLOAT,
    attempts INT,
    created_at TIMESTAMP DEFAULT NOW(),
    INDEX idx_task_id (task_id)
);
```

#### Workers Table
```sql
CREATE TABLE workers (
    worker_id VARCHAR(100) PRIMARY KEY,
    status VARCHAR(20) NOT NULL, -- active, idle, error, offline
    last_heartbeat TIMESTAMP,
    current_tasks INT DEFAULT 0,
    total_tasks_completed INT DEFAULT 0,
    total_tasks_failed INT DEFAULT 0,
    cpu_usage FLOAT,
    memory_usage FLOAT,
    registered_at TIMESTAMP DEFAULT NOW(),
    INDEX idx_status (status),
    INDEX idx_last_heartbeat (last_heartbeat)
);
```

#### Metrics Table
```sql
CREATE TABLE metrics (
    metric_id SERIAL PRIMARY KEY,
    metric_type VARCHAR(50) NOT NULL, -- health, load, error, performance
    metric_name VARCHAR(100) NOT NULL,
    value FLOAT,
    tags JSONB,
    timestamp TIMESTAMP DEFAULT NOW(),
    INDEX idx_metric_type (metric_type),
    INDEX idx_timestamp (timestamp)
);
```

**High Availability**:
- Primary database for writes
- Read replicas for queries
- Automatic failover
- Connection pooling (PgBouncer)

### 5. Monitoring Stack Integration

#### System Health Monitoring

**Metrics Collected**:
- CPU usage per worker
- Memory usage per worker
- Disk I/O
- Network bandwidth
- Browser instance health
- Database connection pool status

**Integration Points**:
- Prometheus exporters on each worker
- Health check endpoints on API nodes
- Database connection monitoring

**Alerts**:
- CPU > 80% for 5 minutes
- Memory > 90% for 5 minutes
- Worker offline for > 1 minute
- Database connection failures

#### System Current Load Monitoring

**Metrics Collected**:
- Queue depth (per priority level)
- Active worker count
- Tasks per second (throughput)
- Average task duration
- Pending tasks count
- Processing tasks count

**Integration Points**:
- RabbitMQ management API
- Worker status from database
- Real-time metrics from Prometheus

**Dashboards**:
- Current load overview
- Queue depth trends
- Worker utilization
- Throughput graphs

#### System Error Logging

**Error Types Tracked**:
- Task failures (with error messages)
- Worker crashes
- Browser automation errors
- Database connection errors
- RabbitMQ connection errors
- Network timeouts

**Integration Points**:
- ELK Stack (Elasticsearch, Logstash, Kibana)
- Structured logging from all services
- Error aggregation and alerting

**Error Categories**:
- Critical: System down, database failure
- High: Worker failures, queue overflow
- Medium: Task timeouts, browser errors
- Low: Warnings, retries

### 6. Failover and Recovery Mechanisms

#### RabbitMQ Failover

**Strategy**:
- RabbitMQ cluster with 3 nodes
- Mirrored queues across nodes
- Automatic failover to healthy node
- Message persistence enabled

**Recovery**:
- Automatic reconnection on connection loss
- Message requeue on worker failure
- Dead letter queue for unrecoverable messages

#### Database Failover

**Strategy**:
- Primary-Replica setup
- Automatic failover using Patroni/Stolon
- Read queries routed to replicas
- Write queries to primary

**Recovery**:
- Automatic promotion of replica to primary
- Connection retry logic
- Transaction rollback on failure

#### Worker Failover

**Strategy**:
- Health check every 30 seconds
- Automatic worker removal on failure
- Task requeue on worker death
- Auto-scaling to replace failed workers

**Recovery**:
- Failed tasks automatically requeued
- Worker restart on crash
- Graceful shutdown handling

#### API Node Failover

**Strategy**:
- Multiple API nodes behind load balancer
- Health check endpoints
- Automatic removal of unhealthy nodes
- Session affinity not required (stateless)

**Recovery**:
- Automatic node restart
- Load balancer routes away from failed nodes
- New nodes automatically added to pool

## Data Flow

### Task Creation Flow

```
1. Client → API Gateway
2. API Gateway → Validate request
3. API Gateway → Create task in database (status: pending)
4. API Gateway → Publish message to RabbitMQ
5. API Gateway → Return TaskID to client
```

### Task Processing Flow

```
1. Worker → Consume message from RabbitMQ
2. Worker → Update task status (processing) in database
3. Worker → Initialize browser with stealth techniques
4. Worker → Execute reCAPTCHA solving
5. Worker → Update task with result in database
6. Worker → Acknowledge message in RabbitMQ
```

### Result Retrieval Flow

```
1. Client → API Gateway (with TaskID)
2. API Gateway → Query database for task status
3. API Gateway → Return result or status to client
```

## Scaling Strategy

### Horizontal Scaling

**API Layer**:
- Add/remove API nodes based on request rate
- Load balancer distributes traffic

**Worker Layer**:
- Auto-scale based on queue depth
- Scale up: queue_depth > threshold
- Scale down: queue_depth < threshold and idle time > 5 min

**Database Layer**:
- Read replicas for query scaling
- Connection pooling for efficiency

### Vertical Scaling

- Increase worker browser instances per node
- Increase database resources
- Optimize browser memory usage

## Security Considerations

- API authentication (API keys, OAuth)
- Database encryption at rest
- RabbitMQ SSL/TLS
- Network isolation (VPC)
- Secrets management (Vault/AWS Secrets Manager)

## Performance Targets

- API response time: < 100ms (task creation)
- Task processing time: 5-15 seconds
- Throughput: 1000+ tasks/minute
- Availability: 99.9% uptime
- Error rate: < 1%
