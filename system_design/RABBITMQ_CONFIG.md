# RabbitMQ Configuration

## Exchange Configuration

### Exchange: `recaptcha.tasks`
- **Type**: Topic
- **Durable**: Yes
- **Auto-delete**: No

## Queue Configuration

### High Priority Queue
```yaml
Name: recaptcha.tasks.high
Durable: true
Arguments:
  x-max-priority: 10
  x-message-ttl: 60000  # 60 seconds
  x-dead-letter-exchange: recaptcha.dlq
  x-dead-letter-routing-key: failed.high
```

### Normal Priority Queue
```yaml
Name: recaptcha.tasks.normal
Durable: true
Arguments:
  x-max-priority: 10
  x-message-ttl: 300000  # 5 minutes
  x-dead-letter-exchange: recaptcha.dlq
  x-dead-letter-routing-key: failed.normal
```

### Low Priority Queue
```yaml
Name: recaptcha.tasks.low
Durable: true
Arguments:
  x-max-priority: 10
  x-message-ttl: 1800000  # 30 minutes
  x-dead-letter-exchange: recaptcha.dlq
  x-dead-letter-routing-key: failed.low
```

### Dead Letter Queue
```yaml
Name: recaptcha.dlq
Durable: true
Arguments:
  x-message-ttl: 604800000  # 7 days
```

## Routing Keys

- `task.high` → High priority queue
- `task.normal` → Normal priority queue
- `task.low` → Low priority queue
- `failed.*` → Dead letter queue

## Message Format

```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "url": "https://cd.captchaaiplus.com/recaptcha-v3-2.php",
  "min_score": 0.7,
  "max_retries": 3,
  "timeout": 60,
  "priority": "normal",
  "created_at": "2024-01-15T10:30:00Z",
  "retry_count": 0
}
```

## Cluster Configuration

- **Nodes**: 3 (minimum for HA)
- **Queue Mirroring**: All queues mirrored across nodes
- **HA Policy**: `ha-mode: all`
- **Synchronization**: Automatic

## Monitoring

- Queue depth monitoring
- Message rate monitoring
- Connection monitoring
- Node health monitoring
