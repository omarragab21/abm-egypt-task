# System Design Documentation

## Overview

This directory contains comprehensive system architecture documentation for the reCAPTCHA v3 Solving System, including message queue distribution, worker scaling, database design, monitoring, and failover mechanisms.

## Files in This Directory

### 1. ARCHITECTURE.md
Complete system architecture diagram and component descriptions:
- API Gateway Layer
- Message Queue System (RabbitMQ)
- Worker Node Architecture
- SQL Database Design
- Monitoring Stack
- Failover Mechanisms

### 2. DATABASE_SCHEMA.sql
PostgreSQL database schema with:
- Tables (tasks, results, workers, metrics, error_logs)
- Indexes for performance
- Views for common queries
- Functions for automation
- Triggers for data consistency

### 3. RABBITMQ_CONFIG.md
RabbitMQ configuration:
- Exchange setup
- Queue definitions (high/normal/low priority)
- Dead letter queue
- Routing keys
- Cluster configuration

### 4. MONITORING_SETUP.md
Monitoring stack integration:
- Prometheus metrics collection
- Grafana dashboards
- ELK stack for logging
- System health monitoring
- Current load monitoring
- Error logging

### 5. WORKER_ARCHITECTURE.md
Worker node design:
- Horizontal scaling strategy
- Browser pool management
- Task processing flow
- Failover mechanisms
- Performance optimization

## Design Principles

### 1. Scalability
- **Horizontal Scaling**: Add/remove worker nodes based on load
- **Auto-scaling**: Automatic scaling based on queue depth
- **Database Replication**: Read replicas for query scaling

### 2. Reliability
- **High Availability**: Multiple nodes for each component
- **Failover**: Automatic failover for all components
- **Data Persistence**: All critical data persisted

### 3. Observability
- **Comprehensive Monitoring**: Health, load, errors, performance
- **Structured Logging**: All services log in structured format
- **Alerting**: Proactive alerts for issues

### 4. Performance
- **Message Queue**: Non-blocking task distribution
- **Connection Pooling**: Efficient resource usage
- **Browser Reuse**: Optimize browser instance usage

## Architecture Highlights

### Message Queue System
- **RabbitMQ** for task distribution
- Priority queues (high/normal/low)
- Dead letter queue for failed tasks
- Cluster mode for high availability

### Worker Scaling
- **Auto-scaling** based on queue depth
- Minimum 2 workers, maximum 50
- Dynamic scaling based on load
- Health-based worker management

### Database Design
- **PostgreSQL** with primary-replica setup
- Comprehensive schema for tasks, results, workers
- Views and functions for common operations
- Automatic cleanup of old data

### Monitoring Integration
- **Prometheus** for metrics collection
- **Grafana** for visualization
- **ELK Stack** for logging
- Health checks on all services

### Failover Mechanisms
- **RabbitMQ**: Cluster with queue mirroring
- **Database**: Automatic failover with Patroni
- **Workers**: Automatic replacement on failure
- **API Nodes**: Load balancer with health checks

## Deployment Architecture

### Production Setup

```
┌─────────────────────────────────────────────────┐
│              Load Balancer (Nginx)              │
└────────────────────┬────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        ▼            ▼            ▼
   ┌─────────┐  ┌─────────┐  ┌─────────┐
   │ API 1   │  │ API 2   │  │ API 3   │
   └────┬────┘  └────┬────┘  └────┬────┘
        │            │            │
        └────────────┼────────────┘
                     │
                     ▼
        ┌──────────────────────┐
        │   RabbitMQ Cluster    │
        │  (3 nodes, mirrored)  │
        └───────────┬────────────┘
                    │
        ┌───────────┼───────────┐
        ▼           ▼           ▼
   ┌─────────┐ ┌─────────┐ ┌─────────┐
   │Worker 1 │ │Worker 2 │ │Worker N │
   │(Auto)   │ │(Auto)   │ │(Auto)   │
   └────┬────┘ └────┬────┘ └────┬────┘
        │           │           │
        └───────────┼───────────┘
                    │
        ┌───────────┼───────────┐
        ▼           ▼           ▼
   ┌─────────┐ ┌─────────┐ ┌─────────┐
   │Postgres │ │Replica 1│ │Replica 2│
   │Primary  │ │(Read)   │ │(Read)   │
   └─────────┘ └─────────┘ └─────────┘
```

## Key Features

✅ **Message Queue**: RabbitMQ with priority queues  
✅ **Horizontal Scaling**: Auto-scaling workers  
✅ **Database**: PostgreSQL with replication  
✅ **Monitoring**: Comprehensive observability  
✅ **Failover**: Automatic recovery mechanisms  
✅ **High Availability**: Multi-node architecture  

## Technology Stack

- **API Framework**: FastAPI
- **Message Queue**: RabbitMQ
- **Database**: PostgreSQL
- **Monitoring**: Prometheus + Grafana
- **Logging**: ELK Stack
- **Browser Automation**: Playwright
- **Container Orchestration**: Kubernetes (recommended)

## Next Steps

1. Implement worker node code
2. Set up RabbitMQ cluster
3. Configure database replication
4. Deploy monitoring stack
5. Set up auto-scaling
6. Configure alerting rules
