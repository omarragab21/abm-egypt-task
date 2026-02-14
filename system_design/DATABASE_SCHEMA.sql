-- PostgreSQL Database Schema for reCAPTCHA v3 Solving System

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Tasks Table
CREATE TABLE tasks (
    task_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    url TEXT NOT NULL,
    min_score FLOAT DEFAULT 0.7,
    max_retries INT DEFAULT 3,
    timeout INT DEFAULT 60,
    priority VARCHAR(20) DEFAULT 'normal',
    created_at TIMESTAMP DEFAULT NOW(),
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    worker_id VARCHAR(100),
    error_message TEXT,
    attempts INT DEFAULT 0,
    CONSTRAINT status_check CHECK (status IN ('pending', 'processing', 'completed', 'failed', 'cancelled')),
    CONSTRAINT priority_check CHECK (priority IN ('high', 'normal', 'low'))
);

CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_created_at ON tasks(created_at);
CREATE INDEX idx_tasks_worker_id ON tasks(worker_id);
CREATE INDEX idx_tasks_priority ON tasks(priority);

-- Results Table
CREATE TABLE results (
    result_id SERIAL PRIMARY KEY,
    task_id UUID NOT NULL REFERENCES tasks(task_id) ON DELETE CASCADE,
    token TEXT,
    token_prefix VARCHAR(50),
    token_length INT,
    score FLOAT,
    success_text TEXT,
    has_token BOOLEAN DEFAULT FALSE,
    meets_min_score BOOLEAN DEFAULT FALSE,
    duration FLOAT,
    attempts INT DEFAULT 1,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(task_id)
);

CREATE INDEX idx_results_task_id ON results(task_id);
CREATE INDEX idx_results_score ON results(score);
CREATE INDEX idx_results_has_token ON results(has_token);

-- Workers Table
CREATE TABLE workers (
    worker_id VARCHAR(100) PRIMARY KEY,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    last_heartbeat TIMESTAMP DEFAULT NOW(),
    current_tasks INT DEFAULT 0,
    max_concurrent_tasks INT DEFAULT 5,
    total_tasks_completed INT DEFAULT 0,
    total_tasks_failed INT DEFAULT 0,
    cpu_usage FLOAT,
    memory_usage FLOAT,
    memory_total BIGINT,
    disk_usage FLOAT,
    registered_at TIMESTAMP DEFAULT NOW(),
    last_seen_at TIMESTAMP DEFAULT NOW(),
    version VARCHAR(50),
    CONSTRAINT worker_status_check CHECK (status IN ('active', 'idle', 'error', 'offline', 'maintenance'))
);

CREATE INDEX idx_workers_status ON workers(status);
CREATE INDEX idx_workers_last_heartbeat ON workers(last_heartbeat);

-- Metrics Table
CREATE TABLE metrics (
    metric_id SERIAL PRIMARY KEY,
    metric_type VARCHAR(50) NOT NULL,
    metric_name VARCHAR(100) NOT NULL,
    value FLOAT,
    tags JSONB,
    worker_id VARCHAR(100),
    timestamp TIMESTAMP DEFAULT NOW(),
    CONSTRAINT metric_type_check CHECK (metric_type IN ('health', 'load', 'error', 'performance', 'business'))
);

CREATE INDEX idx_metrics_type ON metrics(metric_type);
CREATE INDEX idx_metrics_timestamp ON metrics(timestamp);
CREATE INDEX idx_metrics_worker_id ON metrics(worker_id);
CREATE INDEX idx_metrics_name ON metrics(metric_name);

-- Error Logs Table
CREATE TABLE error_logs (
    log_id SERIAL PRIMARY KEY,
    task_id UUID REFERENCES tasks(task_id),
    worker_id VARCHAR(100) REFERENCES workers(worker_id),
    error_type VARCHAR(50) NOT NULL,
    error_message TEXT NOT NULL,
    stack_trace TEXT,
    severity VARCHAR(20) DEFAULT 'medium',
    context JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    CONSTRAINT severity_check CHECK (severity IN ('critical', 'high', 'medium', 'low'))
);

CREATE INDEX idx_error_logs_task_id ON error_logs(task_id);
CREATE INDEX idx_error_logs_worker_id ON error_logs(worker_id);
CREATE INDEX idx_error_logs_severity ON error_logs(severity);
CREATE INDEX idx_error_logs_created_at ON error_logs(created_at);
CREATE INDEX idx_error_logs_error_type ON error_logs(error_type);

-- Proxy Health Table
CREATE TABLE proxy_health (
    proxy_id SERIAL PRIMARY KEY,
    proxy_address VARCHAR(255) NOT NULL UNIQUE,
    proxy_type VARCHAR(10) NOT NULL,
    fail_count INT DEFAULT 0,
    success_count INT DEFAULT 0,
    last_success_at TIMESTAMP,
    last_failure_at TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    CONSTRAINT proxy_type_check CHECK (proxy_type IN ('v4', 'v6'))
);

CREATE INDEX idx_proxy_health_active ON proxy_health(is_active);
CREATE INDEX idx_proxy_health_fail_count ON proxy_health(fail_count);
CREATE INDEX idx_proxy_health_type ON proxy_health(proxy_type);

-- System Health Snapshot Table
CREATE TABLE system_health_snapshots (
    snapshot_id SERIAL PRIMARY KEY,
    total_workers INT NOT NULL,
    active_workers INT NOT NULL,
    idle_workers INT NOT NULL,
    queue_depth_high INT DEFAULT 0,
    queue_depth_normal INT DEFAULT 0,
    queue_depth_low INT DEFAULT 0,
    active_tasks INT DEFAULT 0,
    completed_tasks_last_hour INT DEFAULT 0,
    failed_tasks_last_hour INT DEFAULT 0,
    avg_task_duration FLOAT,
    avg_cpu_usage FLOAT,
    avg_memory_usage FLOAT,
    database_connections INT,
    timestamp TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_health_snapshots_timestamp ON system_health_snapshots(timestamp);

-- Views for Common Queries

-- Active Tasks View
CREATE VIEW active_tasks AS
SELECT 
    t.task_id,
    t.status,
    t.url,
    t.priority,
    t.created_at,
    t.worker_id,
    w.status as worker_status,
    EXTRACT(EPOCH FROM (NOW() - t.started_at)) as processing_duration
FROM tasks t
LEFT JOIN workers w ON t.worker_id = w.worker_id
WHERE t.status IN ('pending', 'processing');

-- Worker Statistics View
CREATE VIEW worker_statistics AS
SELECT 
    w.worker_id,
    w.status,
    w.current_tasks,
    w.total_tasks_completed,
    w.total_tasks_failed,
    CASE 
        WHEN w.total_tasks_completed + w.total_tasks_failed > 0 
        THEN (w.total_tasks_completed::FLOAT / (w.total_tasks_completed + w.total_tasks_failed)) * 100
        ELSE 0 
    END as success_rate,
    w.cpu_usage,
    w.memory_usage,
    w.last_heartbeat,
    EXTRACT(EPOCH FROM (NOW() - w.last_heartbeat)) as seconds_since_heartbeat
FROM workers w;

-- Task Statistics View
CREATE VIEW task_statistics AS
SELECT 
    DATE_TRUNC('hour', created_at) as hour,
    status,
    priority,
    COUNT(*) as task_count,
    AVG(EXTRACT(EPOCH FROM (completed_at - started_at))) as avg_duration,
    COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed_count,
    COUNT(CASE WHEN status = 'failed' THEN 1 END) as failed_count
FROM tasks
WHERE created_at >= NOW() - INTERVAL '24 hours'
GROUP BY DATE_TRUNC('hour', created_at), status, priority;

-- Functions

-- Function to clean up old tasks (older than 7 days)
CREATE OR REPLACE FUNCTION cleanup_old_tasks()
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    DELETE FROM tasks 
    WHERE created_at < NOW() - INTERVAL '7 days' 
    AND status IN ('completed', 'failed', 'cancelled');
    
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- Function to update worker heartbeat
CREATE OR REPLACE FUNCTION update_worker_heartbeat(
    p_worker_id VARCHAR(100),
    p_cpu_usage FLOAT,
    p_memory_usage FLOAT,
    p_current_tasks INT
)
RETURNS VOID AS $$
BEGIN
    UPDATE workers
    SET 
        last_heartbeat = NOW(),
        last_seen_at = NOW(),
        cpu_usage = p_cpu_usage,
        memory_usage = p_memory_usage,
        current_tasks = p_current_tasks,
        status = CASE 
            WHEN EXTRACT(EPOCH FROM (NOW() - last_heartbeat)) > 120 THEN 'offline'
            WHEN p_cpu_usage > 90 OR p_memory_usage > 90 THEN 'error'
            WHEN p_current_tasks = 0 THEN 'idle'
            ELSE 'active'
        END
    WHERE worker_id = p_worker_id;
END;
$$ LANGUAGE plpgsql;

-- Triggers

-- Trigger to update task completed_at timestamp
CREATE OR REPLACE FUNCTION update_task_completed_at()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.status IN ('completed', 'failed', 'cancelled') AND OLD.status NOT IN ('completed', 'failed', 'cancelled') THEN
        NEW.completed_at = NOW();
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER task_status_change
BEFORE UPDATE ON tasks
FOR EACH ROW
EXECUTE FUNCTION update_task_completed_at();

-- Trigger to update worker statistics
CREATE OR REPLACE FUNCTION update_worker_stats()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.status = 'completed' THEN
        UPDATE workers
        SET total_tasks_completed = total_tasks_completed + 1
        WHERE worker_id = NEW.worker_id;
    ELSIF NEW.status = 'failed' THEN
        UPDATE workers
        SET total_tasks_failed = total_tasks_failed + 1
        WHERE worker_id = NEW.worker_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER task_completion_stats
AFTER UPDATE ON tasks
FOR EACH ROW
WHEN (OLD.status IS DISTINCT FROM NEW.status)
EXECUTE FUNCTION update_worker_stats();
