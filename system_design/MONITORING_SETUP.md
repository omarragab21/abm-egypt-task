# Monitoring Stack Integration

## Overview

Comprehensive monitoring system for tracking system health, load, errors, and performance metrics across all microservices.

## Monitoring Components

### 1. Prometheus (Metrics Collection)

**Deployment**: One Prometheus instance per environment

**Scraping Targets**:
- API nodes (port 9090)
- Worker nodes (port 9091)
- RabbitMQ (port 15692)
- PostgreSQL (via postgres_exporter)
- Node exporters (system metrics)

**Scrape Interval**: 15 seconds

**Retention**: 30 days

### 2. Grafana (Visualization)

**Dashboards**:
- System Health Overview
- Worker Performance
- Queue Metrics
- Error Rates
- Business Metrics

**Data Source**: Prometheus

**Alert Rules**: Integrated with Alertmanager

### 3. ELK Stack (Logging)

**Components**:
- **Elasticsearch**: Log storage and indexing
- **Logstash**: Log processing and enrichment
- **Kibana**: Log visualization and search

**Log Sources**:
- API nodes (structured JSON logs)
- Worker nodes (structured JSON logs)
- RabbitMQ logs
- Database logs
- System logs

## Integration Points

### API Nodes

**Metrics Exposed**:
```python
# Prometheus metrics
api_requests_total{method, endpoint, status}
api_request_duration_seconds{method, endpoint}
api_active_connections
api_task_creation_total
api_task_retrieval_total
```

**Health Endpoint**: `/health`
```json
{
  "status": "healthy",
  "database_connected": true,
  "rabbitmq_connected": true,
  "uptime_seconds": 3600
}
```

### Worker Nodes

**Metrics Exposed**:
```python
# Prometheus metrics
worker_tasks_processed_total{status}
worker_task_duration_seconds
worker_browser_instances_active
worker_cpu_usage_percent
worker_memory_usage_bytes
worker_queue_consumption_rate
```

**Health Endpoint**: `/health`
```json
{
  "status": "active",
  "browser_instances": 3,
  "current_tasks": 2,
  "cpu_usage": 45.2,
  "memory_usage": 60.1
}
```

### RabbitMQ

**Metrics Exposed**:
- Queue depth per queue
- Message rate (publish/consume)
- Connection count
- Node status

**Management API**: Port 15672

### PostgreSQL

**Metrics Exposed** (via postgres_exporter):
- Connection count
- Query performance
- Replication lag
- Database size
- Table statistics

## System Health Monitoring

### Metrics Collected

1. **CPU Usage**
   - Per worker node
   - Per API node
   - System-wide average

2. **Memory Usage**
   - Per worker node
   - Per API node
   - Available memory
   - Browser instance memory

3. **Disk I/O**
   - Read/write rates
   - Disk space usage
   - I/O wait time

4. **Network**
   - Bandwidth usage
   - Connection count
   - Latency

5. **Application Health**
   - API response times
   - Worker processing times
   - Database query times

### Health Check Endpoints

**API Health**: `GET /health`
```json
{
  "status": "healthy",
  "components": {
    "database": "healthy",
    "rabbitmq": "healthy",
    "cache": "healthy"
  },
  "uptime": 3600
}
```

**Worker Health**: `GET /health`
```json
{
  "status": "active",
  "browsers": {
    "active": 3,
    "max": 5
  },
  "tasks": {
    "current": 2,
    "completed_today": 150
  }
}
```

### Alerting Rules

**Critical Alerts**:
- CPU > 90% for 5 minutes
- Memory > 95% for 5 minutes
- Worker offline > 2 minutes
- Database connection failures
- RabbitMQ node down

**Warning Alerts**:
- CPU > 80% for 10 minutes
- Memory > 85% for 10 minutes
- Queue depth > 1000
- Error rate > 5%

## System Current Load Monitoring

### Metrics Collected

1. **Queue Metrics**
   - Queue depth (per priority)
   - Message rate (publish/consume)
   - Consumer count
   - Unacknowledged messages

2. **Worker Metrics**
   - Active worker count
   - Idle worker count
   - Tasks per worker
   - Worker utilization

3. **Task Metrics**
   - Tasks per second (throughput)
   - Pending tasks
   - Processing tasks
   - Average task duration

4. **API Metrics**
   - Requests per second
   - Active connections
   - Response times
   - Error rates

### Load Dashboards

**Real-time Load Dashboard**:
- Current queue depths
- Active workers
- Tasks in flight
- Throughput (tasks/sec)
- API request rate

**Historical Load Dashboard**:
- Queue depth trends
- Worker scaling events
- Peak load times
- Capacity planning data

### Auto-scaling Triggers

**Scale Up**:
- Queue depth > 100 for 2 minutes
- Average task wait time > 10 seconds
- Worker utilization > 80%

**Scale Down**:
- Queue depth < 10 for 10 minutes
- Worker utilization < 30%
- Idle workers > 50% of total

## System Error Logging

### Error Categories

1. **Critical Errors**
   - System crashes
   - Database failures
   - RabbitMQ failures
   - Worker node failures

2. **High Priority Errors**
   - Task processing failures
   - Browser automation errors
   - Network timeouts
   - Authentication failures

3. **Medium Priority Errors**
   - Retryable errors
   - Temporary failures
   - Resource exhaustion

4. **Low Priority Errors**
   - Warnings
   - Non-critical failures
   - Deprecated feature usage

### Error Log Structure

```json
{
  "timestamp": "2024-01-15T10:30:00Z",
  "level": "ERROR",
  "service": "worker",
  "worker_id": "worker-001",
  "task_id": "550e8400-...",
  "error_type": "BrowserError",
  "error_message": "Navigation timeout",
  "stack_trace": "...",
  "context": {
    "url": "https://...",
    "attempt": 2,
    "max_retries": 3
  },
  "severity": "high"
}
```

### Error Aggregation

**Error Rates**:
- Errors per minute
- Errors by type
- Errors by service
- Errors by severity

**Error Trends**:
- Error rate over time
- Error type distribution
- Service error comparison

### Alerting on Errors

**Critical Error Alerts**:
- Error rate > 10% for 5 minutes
- Critical errors > 5 in 1 minute
- Service unavailable

**Warning Alerts**:
- Error rate > 5% for 10 minutes
- High priority errors > 20 in 5 minutes

## Failover and Recovery Mechanisms

### RabbitMQ Failover

**Cluster Setup**:
- 3-node cluster (minimum for HA)
- Queue mirroring enabled
- Automatic failover

**Recovery**:
- Automatic reconnection
- Message requeue on failure
- Dead letter queue for failed messages

**Monitoring**:
- Node health checks
- Queue mirror status
- Connection monitoring

### Database Failover

**Setup**:
- Primary + 2 replicas
- Automatic failover (Patroni)
- Read queries to replicas
- Write queries to primary

**Recovery**:
- Automatic promotion
- Connection retry logic
- Transaction rollback

**Monitoring**:
- Replication lag
- Connection pool status
- Query performance

### Worker Failover

**Health Checks**:
- Heartbeat every 30 seconds
- Browser instance health
- Task processing health

**Recovery**:
- Automatic worker removal
- Task requeue
- Auto-scaling replacement

**Monitoring**:
- Worker status
- Heartbeat monitoring
- Task distribution

### API Node Failover

**Load Balancer**:
- Health check every 10 seconds
- Automatic node removal
- Session affinity (not required)

**Recovery**:
- Automatic restart
- Health check recovery
- Traffic redistribution

## Monitoring Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Application Layer                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐            │
│  │ API Node │  │  Worker  │  │  Worker  │            │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘            │
└───────┼──────────────┼──────────────┼──────────────────┘
        │              │              │
        │ Metrics      │ Metrics      │ Metrics
        ▼              ▼              ▼
┌─────────────────────────────────────────────────────────┐
│              Prometheus (Metrics Collection)             │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Scrape Config:                                  │   │
│  │  - API nodes: :9090/metrics                     │   │
│  │  - Workers: :9091/metrics                        │   │
│  │  - RabbitMQ: :15692/metrics                      │   │
│  │  - PostgreSQL: :9187/metrics                     │   │
│  └──────────────────────────────────────────────────┘   │
└───────────────────────┬──────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────┐
│              Grafana (Visualization)                     │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Dashboards:                                     │   │
│  │  - System Health                                 │   │
│  │  - Current Load                                  │   │
│  │  - Error Logging                                 │   │
│  │  - Performance                                    │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│              ELK Stack (Logging)                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐            │
│  │ Logstash │→ │Elasticsearch│→│  Kibana  │            │
│  └────┬─────┘  └──────────┘  └──────────┘            │
└───────┼──────────────────────────────────────────────────┘
        │
        │ Logs
        ▼
┌─────────────────────────────────────────────────────────┐
│              Application Services                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐            │
│  │ API Node │  │  Worker  │  │  Worker  │            │
│  └──────────┘  └──────────┘  └──────────┘            │
└─────────────────────────────────────────────────────────┘
```

## Alerting Configuration

### Alertmanager

**Routes**:
- Critical → PagerDuty/Slack
- High → Slack/Email
- Medium → Email
- Low → Dashboard only

**Grouping**: By alert type and severity

**Silencing**: Manual and automatic

## Performance Metrics

### Key Performance Indicators (KPIs)

1. **Throughput**
   - Tasks processed per minute
   - API requests per second
   - Messages consumed per second

2. **Latency**
   - Task processing time (p50, p95, p99)
   - API response time
   - Queue wait time

3. **Reliability**
   - Success rate
   - Error rate
   - Uptime percentage

4. **Efficiency**
   - Worker utilization
   - Resource usage
   - Cost per task
