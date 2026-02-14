# Worker Node Architecture

## Overview

Worker nodes are horizontally scalable instances that consume tasks from RabbitMQ and process reCAPTCHA challenges using browser automation.

## Worker Node Structure

```
┌─────────────────────────────────────────────────┐
│              Worker Node                         │
│  ┌───────────────────────────────────────────┐ │
│  │         Task Consumer                      │ │
│  │  - RabbitMQ Connection                    │ │
│  │  - Message Acknowledgment                  │ │
│  │  - Error Handling                          │ │
│  └─────────────────┬─────────────────────────┘ │
│                    │                             │
│                    ▼                             │
│  ┌───────────────────────────────────────────┐ │
│  │         Task Processor                     │ │
│  │  - Task Validation                         │ │
│  │  - Browser Management                      │ │
│  │  - Result Processing                       │ │
│  └─────────────────┬─────────────────────────┘ │
│                    │                             │
│                    ▼                             │
│  ┌───────────────────────────────────────────┐ │
│  │    Browser Pool Manager                   │ │
│  │  ┌──────────┐  ┌──────────┐  ┌────────┐ │ │
│  │  │Browser 1 │  │Browser 2 │  │Browser3│ │ │
│  │  │- Stealth │  │- Stealth │  │- Stealth│ │ │
│  │  │- Proxy   │  │- Proxy   │  │- Proxy  │ │ │
│  │  └──────────┘  └──────────┘  └────────┘ │ │
│  └───────────────────────────────────────────┘ │
│                    │                             │
│                    ▼                             │
│  ┌───────────────────────────────────────────┐ │
│  │         Health Monitor                     │ │
│  │  - Heartbeat to Database                   │ │
│  │  - Metrics to Prometheus                  │ │
│  │  - Logs to ELK                            │ │
│  └───────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────┘
```

## Horizontal Scaling Strategy

### Auto-scaling Configuration

**Scaling Metrics**:
- Queue depth (primary)
- Worker utilization
- Task wait time
- Error rate

**Scaling Rules**:

**Scale Up**:
```yaml
Conditions:
  - Queue depth > 100 for 2 minutes
  - OR Average task wait time > 10 seconds
  - OR Worker utilization > 80% for 5 minutes

Action:
  - Add 1 worker node
  - Wait 2 minutes before next scale action
  - Max workers: 50
```

**Scale Down**:
```yaml
Conditions:
  - Queue depth < 10 for 10 minutes
  - AND Worker utilization < 30% for 10 minutes
  - AND Idle workers > 50% of total

Action:
  - Remove 1 worker node
  - Wait 5 minutes before next scale action
  - Min workers: 2
```

### Worker Registration

**On Startup**:
1. Generate unique worker_id
2. Register in database
3. Start consuming from RabbitMQ
4. Begin sending heartbeats

**On Shutdown**:
1. Stop accepting new tasks
2. Complete current tasks
3. Unregister from database
4. Close browser instances
5. Graceful shutdown

## Worker Configuration

### Browser Pool

**Per Worker**:
- 3-5 browser instances
- Each with stealth configuration
- Independent proxy rotation
- Isolated contexts

**Browser Lifecycle**:
- Created on worker start
- Reused across tasks
- Restarted on error
- Closed on worker shutdown

### Resource Limits

**Per Worker Node**:
- CPU: 2-4 cores
- Memory: 4-8 GB
- Disk: 20 GB
- Network: 100 Mbps

**Per Browser Instance**:
- Memory: ~500 MB
- CPU: ~0.5 cores

## Task Processing Flow

```
1. Worker consumes message from RabbitMQ
   ↓
2. Update task status: pending → processing
   ↓
3. Get available browser from pool
   ↓
4. Get proxy from proxy manager
   ↓
5. Create browser context with stealth
   ↓
6. Execute reCAPTCHA solving
   ↓
7. Extract token and score
   ↓
8. Update task with result
   ↓
9. Acknowledge message in RabbitMQ
   ↓
10. Return browser to pool
```

## Failover Mechanisms

### Worker Failure Detection

**Health Checks**:
- Heartbeat every 30 seconds
- Browser instance health
- Task processing status

**Failure Criteria**:
- No heartbeat for > 2 minutes
- Browser crashes > 3 times
- Task failure rate > 50%

### Recovery Actions

**On Worker Failure**:
1. Mark worker as offline in database
2. Requeue unacknowledged tasks
3. Auto-scale to replace worker
4. Alert monitoring system

**On Browser Failure**:
1. Restart browser instance
2. Retry task with new browser
3. If fails 3 times, mark task as failed

## Monitoring Integration

### Metrics Exposed

```python
# Prometheus metrics
worker_tasks_processed_total{status="completed|failed"}
worker_task_duration_seconds{quantile="0.5|0.95|0.99"}
worker_browser_instances_active
worker_browser_instances_total
worker_cpu_usage_percent
worker_memory_usage_bytes
worker_queue_consumption_rate
worker_errors_total{error_type}
```

### Health Endpoint

**GET /health**
```json
{
  "status": "active",
  "worker_id": "worker-001",
  "browsers": {
    "active": 3,
    "total": 5,
    "healthy": 3
  },
  "tasks": {
    "current": 2,
    "completed_today": 150,
    "failed_today": 5
  },
  "resources": {
    "cpu_usage": 45.2,
    "memory_usage": 60.1,
    "disk_usage": 30.5
  },
  "uptime_seconds": 3600
}
```

## Load Balancing

### Task Distribution

**Strategy**: Round-robin with priority

**Priority Handling**:
- High priority tasks processed first
- Normal priority next
- Low priority last

**Fair Distribution**:
- Each worker gets equal share
- No worker overload
- Dynamic rebalancing

## Performance Optimization

### Browser Reuse
- Reuse browser instances across tasks
- Only restart on errors
- Context isolation per task

### Connection Pooling
- Database connection pool
- RabbitMQ connection reuse
- HTTP connection pooling

### Caching
- Proxy health cache
- Configuration cache
- Result cache (if applicable)
