# Monitoring Runbook

 Operational monitoring runbook for therapeutic-sound-space-design system.

## Table of Contents

- [Monitoring Overview](#monitoring-overview)
- [Metrics and Alerts](#metrics-and-alerts)
- [Health Checks](#health-checks)
- [Incident Response](#incident-response)
- [Performance Monitoring](#performance-monitoring)
- [Log Analysis](#log-analysis)
- [Capacity Planning](#capacity-planning)

---

## Monitoring Overview

### Monitoring Stack

```
┌─────────────────────────────────────────────────────────────┐
│                     Application Layer                       │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  therapeutic-sound-space-design                      │  │
│  │  - State Manager                                     │  │
│  │  - Error Handler                                     │  │
│  │  - Performance Monitor                               │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    Metrics Collection                        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  MetricsRegistry (Prometheus format)                │  │
│  │  - Counters                                          │  │
│  │  - Gauges                                            │  │
│  │  - Histograms                                        │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                   Health Check System                        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  HealthChecker                                       │  │
│  │  - disk_space                                        │  │
│  │  - memory_usage                                      │  │
│  │  - knowledge_base                                    │  │
│  │  - external_services                                 │  │
│  │  - active_sessions                                   │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    Alerting Layer                            │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  AlertManager                                        │  │
│  │  - Webhook notifications                             │  │
│  │  - Email alerts                                      │  │
│  │  - Severity levels                                  │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Key Performance Indicators (KPIs)

| Category | Metric | Target | Alert Threshold |
|----------|--------|--------|-----------------|
| **Availability** | Uptime percentage | ≥99.5% | <99% |
| **Performance** | Average response time | <500ms | >1s |
| **Performance** | P95 response time | <1s | >2s |
| **Throughput** | Requests per second | >100 | <50 |
| **Errors** | Error rate | <1% | >5% |
| **Resources** | CPU usage | <70% | >90% |
| **Resources** | Memory usage | <80% | >95% |
| **Resources** | Disk usage | <80% | >90% |
| **Business** | Active sessions | Track | Drop >50% |
| **Business** | Analysis success rate | >95% | <90% |

---

## Metrics and Alerts

### Critical Metrics

#### 1. Application Metrics

```prometheus
# Request metrics
requests_total{endpoint="/api/analyze"}
request_duration_ms{function="main_harness"}
request_errors_total{function="core_analysis",error_type="timeout"}

# Business metrics
analysis_sessions_total
gate_checks_total{gate="G1"}
gate_failures_total{gate="G2"}

# Quality metrics
degradation_level{session="tsd-12345"}
token_usage{session="tsd-12345"}
```

#### 2. System Metrics

```prometheus
# Resource metrics
active_sessions
memory_usage_mb
cpu_usage_percent

# Knowledge base metrics
knowledge_fetches_total
knowledge_cache_hits_total
knowledge_update_duration_ms

# External service metrics
api_requests_total{service="arxiv"}
api_errors_total{service="semantic_scholar"}
api_duration_ms{service="rss_feeds"}
```

### Alert Rules

#### Critical Alerts (Page Immediately)

```yaml
# Service Down
- alert: ServiceDown
  expr: up{job="therapeutic-sound"} == 0
  for: 1m
  labels:
    severity: critical
  annotations:
    summary: "Service is down"
    description: "Therapeutic sound service has been down for more than 1 minute"

# High Error Rate
- alert: HighErrorRate
  expr: rate(request_errors_total[5m]) > 0.05
  for: 2m
  labels:
    severity: critical
  annotations:
    summary: "High error rate detected"
    description: "Error rate is {{ $value }}% (threshold: 5%)"

# Database Connection Failure
- alert: DatabaseDown
  expr: up{job="postgres"} == 0
  for: 1m
  labels:
    severity: critical
  annotations:
    summary: "Database is down"
    description: "PostgreSQL database has been down for more than 1 minute"
```

#### Warning Alerts (Email Within Hour)

```yaml
# High Memory Usage
- alert: HighMemoryUsage
  expr: memory_usage_mb / total_memory_mb > 0.9
  for: 5m
  labels:
    severity: warning
  annotations:
    summary: "High memory usage"
    description: "Memory usage is {{ $value }}% (threshold: 90%)"

# Disk Space Low
- alert: DiskSpaceLow
  expr: disk_usage_percent > 0.85
  for: 10m
  labels:
    severity: warning
  annotations:
    summary: "Disk space running low"
    description: "Disk usage is {{ $value }}% (threshold: 85%)"

# Slow Response Times
- alert: SlowResponseTimes
  expr: histogram_quantile(0.95, request_duration_ms) > 1000
  for: 5m
  labels:
    severity: warning
  annotations:
    summary: "Slow response times"
    description: "P95 response time is {{ $value }}ms (threshold: 1000ms)"

# Circuit Breaker Open
- alert: CircuitBreakerOpen
  expr: circuit_breaker_state{state="open"} == 1
  for: 5m
  labels:
    severity: warning
  annotations:
    summary: "Circuit breaker open"
    description: "Circuit breaker for {{ $labels.service }} is open"
```

#### Info Alerts (Dashboard Only)

```yaml
# High Throughput
- alert: HighThroughput
  expr: rate(requests_total[5m]) > 100
  labels:
    severity: info
  annotations:
    summary: "High throughput detected"
    description: "Throughput is {{ $value }} requests/sec"

# Knowledge Base Updated
- alert: KnowledgeBaseUpdated
  expr: increase(knowledge_updates_total[1h]) > 0
  labels:
    severity: info
  annotations:
    summary: "Knowledge base updated"
    description: "Knowledge base was updated in the last hour"
```

---

## Health Checks

### Health Check Procedures

#### 1. Manual Health Check

```bash
# Check overall health
python tools/monitoring.py health

# Check specific component
python tools/monitoring.py health --check disk_space

# Export health status
python tools/monitoring.py health --export /tmp/health.json
```

#### 2. Automated Health Monitoring

Add to crontab:

```bash
# Health checks every 5 minutes
*/5 * * * * /opt/therapeutic-sound/venv/bin/python /opt/therapeutic-sound/app/tools/monitoring.py health --export /tmp/health.json

# Metrics collection every minute
* * * * * /opt/therapeutic-sound/venv/bin/python /opt/therapeutic-sound/app/tools/monitoring.py metrics --format prometheus --export /tmp/metrics.prom
```

### Health Check Response

**Healthy Response:**

```json
{
  "overall": "healthy",
  "checks": {
    "disk_space": {
      "status": "healthy",
      "message": "Disk usage normal: 45.2%",
      "duration_ms": 12.5,
      "details": {
        "usage_percent": 45.2,
        "free_gb": 125.3
      }
    },
    "memory_usage": {
      "status": "healthy",
      "message": "Memory usage normal: 65.8%",
      "duration_ms": 8.2,
      "details": {
        "memory_percent": 65.8,
        "rss_mb": 512.3
      }
    }
  }
}
```

**Degraded Response:**

```json
{
  "overall": "degraded",
  "checks": {
    "external_services": {
      "status": "degraded",
      "message": "Services degraded: semantic_scholar",
      "duration_ms": 245.1,
      "details": {
        "degraded": ["semantic_scholar"],
        "unhealthy": []
      }
    }
  }
}
```

---

## Incident Response

### Incident Severity Levels

| Severity | Description | Response Time | Escalation |
|----------|-------------|---------------|------------|
| **P1 - Critical** | System down, total outage | 15 minutes | Immediate executive escalation |
| **P2 - High** | Major functionality impaired | 1 hour | Team lead escalation within 30 mins |
| **P3 - Medium** | Partial functionality degraded | 4 hours | Team lead notification |
| **P4 - Low** | Minor issues, workarounds available | 1 business day | Regular triage |

### Incident Response Procedure

#### 1. Detection (0-5 minutes)

**Actions:**
- Acknowledge alert
- Verify system status
- Determine severity level
- Create incident ticket

**Commands:**
```bash
# Check system status
python tools/monitoring.py health
python tools/error_handler.py summary --hours 1

# View recent errors
journalctl -u therapeutic-sound -n 100 --since "5 minutes ago"
```

#### 2. Investigation (5-15 minutes)

**Actions:**
- Check logs for errors
- Review metrics dashboard
- Identify root cause
- Determine impact scope

**Commands:**
```bash
# Check error patterns
python tools/error_handler.py summary --hours 1

# View performance metrics
python tools/monitoring.py metrics --format json | jq '.[] | select(.name | contains("duration"))'

# Check circuit breakers
python tools/error_handler.py circuit-breakers
```

#### 3. Mitigation (15-60 minutes)

**Actions:**
- Implement temporary fix
- Restore service functionality
- Monitor for stability
- Communicate status

**Common Mitigations:**

**Service Restart:**
```bash
# Graceful restart
systemctl restart therapeutic-sound

# Or with systemd reload
systemctl reload therapeutic-sound
```

**Circuit Breaker Reset:**
```bash
# Check circuit breaker status
python tools/error_handler.py circuit-breakers

# Service will auto-recover after timeout
# No manual intervention needed
```

**Scale Resources:**
```bash
# If resource constrained
# Add more workers in config.yaml
# Or scale horizontally with docker-compose scale
docker-compose up -d --scale app=3
```

**Fallback Mode:**
```bash
# If external services down
# System automatically degrades gracefully
# Monitor degradation level
python tools/state_manager.py summary
```

#### 4. Resolution (60+ minutes)

**Actions:**
- Implement permanent fix
- Update documentation
- Create post-incident report
- Improve monitoring/prevention

**Post-Incident Checklist:**
- [ ] Root cause identified
- [ ] Fix implemented
- [ ] Monitoring updated
- [ ] Documentation updated
- [ ] Team debrief scheduled
- [ ] Improvements tracked

---

## Performance Monitoring

### Performance Baseline

**Target Performance (under normal load):**

```yaml
response_times:
  p50: 200ms
  p95: 500ms
  p99: 1000ms

throughput:
  requests_per_second: 100
  concurrent_sessions: 50

resource_usage:
  cpu_percent: 40
  memory_mb: 1024
  disk_io_read_mb_s: 10
  disk_io_write_mb_s: 5
```

### Performance Analysis Commands

#### 1. Real-time Performance

```bash
# Check current performance
python tools/monitoring.py health

# View live metrics
watch -n 5 'python tools/monitoring.py metrics --format json | jq ".[] | select(.name | contains(\"duration\"))"'
```

#### 2. Historical Performance

```bash
# Run performance analysis
python tools/performance_tests.py --output /tmp/perf_analysis.json

# Compare with baseline
python tools/performance_tests.py --quick
# Expected: >100 ops/s, <100ms avg latency
```

#### 3. Performance Profiling

```bash
# Profile CPU usage
python -m cProfile -o profile.stats -m tools.main
python -c "import pstats; p = pstats.Stats('profile.stats'); p.sort_stats('cumulative').print_stats(20)"

# Profile memory usage
python -m memory_profiler tools/main.py
```

### Performance Tuning

#### 1. Database Optimization

```sql
-- Check slow queries
SELECT query, mean_exec_time, calls
FROM pg_stat_statements
ORDER BY mean_exec_time DESC
LIMIT 10;

-- Create indexes if needed
CREATE INDEX idx_session_created ON sessions (created_at);
CREATE INDEX idx_state_session_id ON state_persistence (session_id);
```

#### 2. Cache Optimization

```python
# Adjust cache sizes in config.yaml
knowledge:
  cache_size_mb: 512
  cache_ttl_seconds: 3600

# Monitor cache effectiveness
# High cache hit ratio indicates good performance
cache_hits / cache_fetches > 0.8 = good
```

#### 3. Worker Pool Optimization

```yaml
# Adjust based on workload
api:
  worker_threads: 4  # Increase for CPU-bound work
  connection_pool_size: 20  # Increase for I/O-bound work
```

---

## Log Analysis

### Log Levels and Messages

**Log Level Guidelines:**

| Level | Usage | Examples |
|-------|-------|----------|
| **DEBUG** | Detailed diagnostics | Function entry/exit, variable values |
| **INFO** | Normal operations | Service started, request processed |
| **WARNING** | Potential issues | Retry attempted, degradation level change |
| **ERROR** | Errors that don't stop service | API call failed, validation error |
| **CRITICAL** | Service-impacting issues | Database down, out of memory |

### Log Analysis Commands

#### 1. Error Pattern Analysis

```bash
# Find all errors in last hour
journalctl -u therapeutic-sound --since "1 hour ago" | grep ERROR

# Count errors by type
journalctl -u therapeutic-sound --since "1 hour ago" | grep ERROR | \
  awk '{print $7}' | sort | uniq -c | sort -rn

# Find timeout errors
grep -i "timeout" /opt/therapeutic-sound/logs/*.log | tail -100
```

#### 2. Performance Analysis from Logs

```bash
# Extract request durations
grep -oP "duration_ms=\K[0-9.]+" /opt/therapeutic-sound/logs/app.log | \
  awk '{sum+=$1; count++} END {print "Average:", sum/count}'

# Find slow requests (>1s)
grep -P "duration_ms=[0-9]{4,}" /opt/therapeutic-sound/logs/app.log
```

#### 3. User Session Analysis

```bash
# Track session lifecycle
grep "session_id" /opt/therapeutic-sound/logs/app.log | \
  awk -F'session_id=' '{print $2}' | sort | uniq -c

# Find failed sessions
grep "ERROR.*session" /opt/therapeutic-sound/logs/app.log
```

### Log Monitoring Setup

```bash
# Real-time log monitoring
tail -f /opt/therapeutic-sound/logs/app.log | \
  grep --line-buffered -E "ERROR|CRITICAL|timeout"

# Log to metrics converter
# Count errors per minute and send to metrics
grep ERROR /opt/therapeutic-sound/logs/app.log | \
  awk -F'T=' '{print $2}' | cut -d'.' -f1 | \
  uniq -c | awk '{print "error_count", $2, $1}'
```

---

## Capacity Planning

### Current Capacity Assessment

**Resource Usage Monitoring:**

```bash
# Check current resource usage
python tools/monitoring.py health --check memory_usage
python tools/monitoring.py health --check disk_space

# View capacity trends
python tools/monitoring.py metrics --format json | \
  jq '.[] | select(.name | contains("usage"))'
```

### Capacity Planning Metrics

**Key Metrics to Track:**

| Metric | Current | Trend | Action Threshold |
|--------|---------|-------|------------------|
| Daily sessions | 500 | ↑10%/week | >1000 |
| Storage used | 20GB | ↑5GB/month | >80% capacity |
| Memory per session | 10MB | Stable | >15MB avg |
| CPU per request | 50ms | Stable | >100ms avg |
| Network I/O | 1GB/day | ↑10%/week | >80% bandwidth |

### Scaling Recommendations

**When to Scale Up (Vertical):**

- CPU usage consistently >70%
- Memory usage consistently >80%
- Single-session performance degraded

**When to Scale Out (Horizontal):**

- Request queue consistently full
- Network bandwidth saturated
- Geographic distribution needed

**Scaling Checklist:**

- [ ] Current utilization documented
- [ ] Growth trends analyzed
- [ ] Scaling option chosen (up/out)
- [ ] Cost implications reviewed
- [ ] Implementation scheduled
- [ ] Monitoring updated
- [ ] Rollback plan prepared

---

## Dashboard Configuration

### Grafana Dashboard JSON

```json
{
  "dashboard": {
    "title": "Therapeutic Sound Space Monitoring",
    "panels": [
      {
        "title": "Request Rate",
        "targets": [
          {
            "expr": "rate(requests_total[5m])",
            "legendFormat": "{{endpoint}}"
          }
        ],
        "type": "graph"
      },
      {
        "title": "Response Time",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, request_duration_ms)",
            "legendFormat": "P95"
          },
          {
            "expr": "histogram_quantile(0.99, request_duration_ms)",
            "legendFormat": "P99"
          }
        ],
        "type": "graph"
      },
      {
        "title": "Error Rate",
        "targets": [
          {
            "expr": "rate(request_errors_total[5m]) / rate(requests_total[5m])",
            "legendFormat": "Error Rate"
          }
        ],
        "type": "graph"
      },
      {
        "title": "Resource Usage",
        "targets": [
          {
            "expr": "memory_usage_mb",
            "legendFormat": "Memory MB"
          },
          {
            "expr": "cpu_usage_percent",
            "legendFormat": "CPU %"
          }
        ],
        "type": "graph"
      },
      {
        "title": "Active Sessions",
        "targets": [
          {
            "expr": "active_sessions",
            "legendFormat": "Sessions"
          }
        ],
        "type": "stat"
      },
      {
        "title": "Service Health",
        "targets": [
          {
            "expr": "health_check_status",
            "legendFormat": "{{check}}"
          }
        ],
        "type": "table"
      }
    ]
  }
}
```

---

## Runbook Maintenance

### Regular Updates

**Monthly Runbook Review:**

- [ ] Verify all procedures still accurate
- [ ] Update contact information
- [ ] Add new monitoring metrics
- [ ] Update escalation procedures
- [ ] Test alert notifications
- [ ] Review incident trends

**Quarterly Improvements:**

- [ ] Conduct runbook training
- [ ] Update based on incidents
- [ ] Improve automation
- [ ] Update capacity planning
- [ ] Review and update KPIs

---

## Contact Information

**On-Call Rotation:**

| Week | On-Call Engineer | Contact | Backup |
|------|------------------|---------|--------|
| Week 1 | John Doe | john@example.com | Jane Smith |
| Week 2 | Jane Smith | jane@example.com | John Doe |
| Week 3 | Bob Johnson | bob@example.com | Alice Brown |
| Week 4 | Alice Brown | alice@example.com | Bob Johnson |

**Escalation Contacts:**

- **Team Lead**: lead@example.com
- **Engineering Manager**: manager@example.com
- **CTO**: cto@example.com

**Service Providers:**

- **Infrastructure**: infra@example.com
- **Database Admin**: dba@example.com
- **Security**: security@example.com

---

## Version Information

- **Runbook Version**: 1.0.0
- **Last Updated**: 2026-07-13
- **Next Review**: 2026-08-13

---

## Appendix

### Quick Reference Commands

```bash
# Health check
python tools/monitoring.py health

# Error summary
python tools/error_handler.py summary

# Metrics export
python tools/monitoring.py metrics --format prometheus

# Performance test
python tools/performance_tests.py --quick

# Config validation
python tools/config_manager.py validate

# State cleanup
python tools/state_manager.py cleanup --max-age 24
```

### Emergency Contacts

- **Critical Incident**: +1-555-0100 (24/7)
- **Non-Critical Issues**: support@example.com
- **Security Incident**: security@example.com
