# Deployment Guide

 Production deployment guide for therapeutic-sound-space-design system.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Environment Setup](#environment-setup)
- [Installation](#installation)
- [Configuration](#configuration)
- [Deployment Methods](#deployment-methods)
- [Monitoring Setup](#monitoring-setup)
- [Maintenance](#maintenance)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

### System Requirements

- **Operating System**: Linux (Ubuntu 20.04+, Debian 11+, RHEL 8+) or Windows Server 2019+
- **Python**: 3.11 or higher
- **Memory**: Minimum 2GB RAM, recommended 4GB+
- **Disk**: Minimum 10GB free space
- **Network**: Internet access for external APIs

### Software Dependencies

```bash
# Core dependencies
python3.11+
pip3
git

# Optional but recommended
docker (for containerized deployment)
nginx (as reverse proxy)
supervisor (process management)
```

---

## Environment Setup

### 1. System User Setup

```bash
# Create dedicated user
sudo useradd -r -s /bin/bash therapeutic-sound
sudo mkdir -p /opt/therapeutic-sound-space-design
sudo chown therapeutic-sound:therapeutic-sound /opt/therapeutic-sound-space-design
```

### 2. Directory Structure

```bash
/opt/therapeutic-sound-space-design/
├── app/                    # Application code
├── venv/                   # Virtual environment
├── logs/                   # Application logs
├── data/                   # Runtime data
│   ├── .state/            # State persistence
│   └── knowledge/         # Knowledge base
├── config/                # Configuration files
└── scripts/               # Deployment scripts
```

---

## Installation

### Method 1: Direct Installation

```bash
# Clone repository
sudo -u therapeutic-sound git clone <repository-url> /opt/therapeutic-sound-space-design/app
cd /opt/therapeutic-sound-space-design/app

# Create virtual environment
sudo -u therapeutic-sound python3 -m venv venv
sudo -u therapeutic-sound venv/bin/pip install --upgrade pip

# Install dependencies
sudo -u therapeutic-sound venv/bin/pip install -r requirements.txt

# Install in development mode
sudo -u therapeutic-sound venv/bin/pip install -e .
```

### Method 2: Docker Installation

```dockerfile
# Dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Create app user
RUN useradd -r -s /bin/bash therapeutic-sound

# Set working directory
WORKDIR /app

# Copy application files
COPY --chown=therapeutic-sound:therapeutic-sound . .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir -e .

# Create directories
RUN mkdir -p logs data/.state data/knowledge && \
    chown -R therapeutic-sound:therapeutic-sound logs data

# Switch to app user
USER therapeutic-sound

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "from tools.monitoring import get_health_checker; exit(0 if get_health_checker().get_overall_health().value == 'healthy' else 1)"

# Default command
CMD ["python", "-m", "tools.main"]
```

Build and run:

```bash
# Build image
docker build -t therapeutic-sound-space-design:latest .

# Run container
docker run -d \
    --name therapeutic-sound \
    -p 8080:8080 \
    -v /opt/therapeutic-data:/app/data \
    -v /opt/therapeutic-config:/app/config \
    -e ENVIRONMENT=production \
    -e LOG_LEVEL=INFO \
    therapeutic-sound-space-design:latest
```

---

## Configuration

### 1. Base Configuration

Create `config/config.yaml`:

```yaml
# Application Configuration
environment: production
debug: false
timezone: UTC
locale: en

# Database Configuration
database:
  host: localhost
  port: 5432
  database: therapeutic_sound
  username: therapeutic_user
  password: ${DB_PASSWORD}  # From environment
  pool_size: 20
  max_overflow: 40

# API Configuration
api:
  timeout: 30
  max_retries: 3
  retry_delay: 1.0
  rate_limit_requests: 100
  rate_limit_period: 60

# Logging Configuration
logging:
  level: INFO
  format: json
  log_dir: logs
  max_file_size_mb: 100
  max_files: 30
  console_output: false

# Security Configuration
security:
  secret_key: ${SECRET_KEY}  # From environment
  allowed_hosts:
    - therapeutic-sound.example.com
  cors_origins:
    - https://therapeutic-sound.example.com
  enable_csrf: true
  session_timeout: 3600

# Monitoring Configuration
monitoring:
  enabled: true
  metrics_port: 9090
  health_check_interval: 60
  alert_webhook_url: ${ALERT_WEBHOOK_URL}
```

### 2. Environment Variables

Create `/etc/therapeutic-sound/environment`:

```bash
# Database
DB_PASSWORD=your_secure_password

# Security
SECRET_KEY=your_32_character_secret_key_here

# Monitoring (optional)
ALERT_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL

# Application
ENVIRONMENT=production
LOG_LEVEL=INFO
METRICS_PORT=9090
```

Load environment variables:

```bash
# Add to deployment script or systemd service
source /etc/therapeutic-sound/environment
```

### 3. Validation

```bash
# Validate configuration
python tools/config_manager.py validate --config config/config.yaml

# Export and review
python tools/config_manager.py export --output config_review.json --include-secrets
```

---

## Deployment Methods

### Method 1: Systemd Service

Create `/etc/systemd/system/therapeutic-sound.service`:

```ini
[Unit]
Description=Therapeutic Sound Space Design Service
After=network.target postgresql.service

[Service]
Type=simple
User=therapeutic-sound
Group=therapeutic-sound
WorkingDirectory=/opt/therapeutic-sound-space-design/app
Environment="PATH=/opt/therapeutic-sound-space-design/venv/bin"
EnvironmentFile=/etc/therapeutic-sound/environment
ExecStart=/opt/therapeutic-sound-space-design/venv/bin/python -m tools.main
ExecReload=/bin/kill -HUP $MAINPID
Restart=always
RestartSec=10
StandardOutput=append:/opt/therapeutic-sound-space-design/logs/stdout.log
StandardError=append:/opt/therapeutic-sound-space-design/logs/stderr.log

# Security
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/opt/therapeutic-sound-space-design/logs
ReadWritePaths=/opt/therapeutic-sound-space-design/data

[Install]
WantedBy=multi-user.target
```

Enable and start service:

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service
sudo systemctl enable therapeutic-sound

# Start service
sudo systemctl start therapeutic-sound

# Check status
sudo systemctl status therapeutic-sound
```

### Method 2: Supervisor

Create `/etc/supervisor/conf.d/therapeutic-sound.conf`:

```ini
[program:therapeutic-sound]
command=/opt/therapeutic-sound-space-design/venv/bin/python -m tools.main
directory=/opt/therapeutic-sound-space-design/app
user=therapeutic-sound
autostart=true
autorestart=true
startretries=3
stderr_logfile=/opt/therapeutic-sound-space-design/logs/supervisor.err.log
stdout_logfile=/opt/therapeutic-sound-space-design/logs/supervisor.out.log
environment=ENVIRONMENT="production",LOG_LEVEL="INFO"
```

### Method 3: Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  app:
    build: .
    image: therapeutic-sound-space-design:latest
    container_name: therapeutic-sound
    restart: unless-stopped
    ports:
      - "8080:8080"
      - "9090:9090"
    volumes:
      - therapeutic-data:/app/data
      - therapeutic-config:/app/config
      - therapeutic-logs:/app/logs
    environment:
      - ENVIRONMENT=production
      - LOG_LEVEL=INFO
      - DB_PASSWORD=${DB_PASSWORD}
      - SECRET_KEY=${SECRET_KEY}
    networks:
      - therapeutic-network
    healthcheck:
      test: ["CMD", "python", "-c", "from tools.monitoring import get_health_checker; exit(0 if get_health_checker().get_overall_health().value == 'healthy' else 1)"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  postgres:
    image: postgres:15-alpine
    container_name: therapeutic-postgres
    restart: unless-stopped
    environment:
      - POSTGRES_DB=therapeutic_sound
      - POSTGRES_USER=therapeutic_user
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    volumes:
      - postgres-data:/var/lib/postgresql/data
    networks:
      - therapeutic-network

  nginx:
    image: nginx:alpine
    container_name: therapeutic-nginx
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    networks:
      - therapeutic-network
    depends_on:
      - app

volumes:
  therapeutic-data:
  therapeutic-config:
  therapeutic-logs:
  postgres-data:

networks:
  therapeutic-network:
    driver: bridge
```

Deploy:

```bash
# Generate .env file
cat > .env << EOF
DB_PASSWORD=your_secure_password
SECRET_KEY=your_32_character_secret_key_here
EOF

# Deploy
docker-compose up -d
```

---

## Monitoring Setup

### 1. Health Checks

Configure health check monitoring:

```bash
# Add to crontab for periodic checks
*/5 * * * * /opt/therapeutic-sound-space-design/venv/bin/python /opt/therapeutic-sound-space-design/app/tools/monitoring.py health --export /tmp/health.json
```

### 2. Metrics Collection

Configure Prometheus scraping:

Create `/etc/prometheus/prometheus.yml`:

```yaml
scrape_configs:
  - job_name: 'therapeutic-sound'
    static_configs:
      - targets: ['localhost:9090']
    scrape_interval: 15s
    metrics_path: /metrics
```

### 3. Log Aggregation

Configure log forwarding (example with rsyslog):

Create `/etc/rsyslog.d/30-therapeutic-sound.conf`:

```
# Forward application logs
$ActionQueueType LinkedList
$ActionQueueSize 10000

if $programname == 'therapeutic-sound' then {
    *.* @@log-server:514
    & stop
}
```

---

## Maintenance

### Daily Tasks

```bash
#!/bin/bash
# daily_maintenance.sh

# Rotate logs
/opt/therapeutic-sound-space-design/venv/bin/python tools/state_manager.py cleanup --max-age 24

# Check disk space
df -h /opt/therapeutic-sound-space-design

# Verify health status
/opt/therapeutic-sound-space-design/venv/bin/python tools/monitoring.py health
```

### Weekly Tasks

```bash
#!/bin/bash
# weekly_maintenance.sh

# Update knowledge base
/opt/therapeutic-sound-space-design/venv/bin/python tools/knowledge_updater.py

# Clean old metrics
/opt/therapeutic-sound-space-design/venv/bin/python -c "from tools.monitoring import get_metrics_registry; get_metrics_registry().clear_old_metrics()"

# Backup configuration
tar -czf /backups/config-$(date +%Y%m%d).tar.gz /opt/therapeutic-sound-space-design/config
```

### Monthly Tasks

```bash
#!/bin/bash
# monthly_maintenance.sh

# Full system backup
tar -czf /backups/full-$(date +%Y%m%d).tar.gz /opt/therapeutic-sound-space-design

# Update dependencies
cd /opt/therapeutic-sound-space-design/app
/opt/therapeutic-sound-space-design/venv/bin/pip install --upgrade -r requirements.txt

# Performance analysis
/opt/therapeutic-sound-space-design/venv/bin/python tools/performance_tests.py --output /tmp/perf-$(date +%Y%m%d).json
```

---

## Troubleshooting

### Common Issues

#### 1. Service Won't Start

**Symptoms**: Service fails to start or crashes immediately

**Diagnosis**:
```bash
# Check service status
sudo systemctl status therapeutic-sound

# View logs
sudo journalctl -u therapeutic-sound -n 100

# Check configuration
python tools/config_manager.py validate
```

**Solutions**:
- Verify configuration file syntax
- Check file permissions
- Ensure environment variables are set
- Verify Python dependencies are installed

#### 2. High Memory Usage

**Symptoms**: Process consuming excessive memory

**Diagnosis**:
```bash
# Check memory usage
ps aux | grep therapeutic-sound

# Monitor with tools
python tools/monitoring.py health --check memory_usage
```

**Solutions**:
- Restart service: `sudo systemctl restart therapeutic-sound`
- Reduce worker threads in configuration
- Enable state cleanup: `python tools/state_manager.py cleanup --max-age 48`

#### 3. Database Connection Errors

**Symptoms**: Unable to connect to database

**Diagnosis**:
```bash
# Test connection
psql -h localhost -U therapeutic_user -d therapeutic_sound

# Check postgres status
sudo systemctl status postgresql
```

**Solutions**:
- Verify database is running
- Check connection parameters in config
- Ensure database user has proper permissions
- Check firewall rules

#### 4. External API Timeouts

**Symptoms**: Frequent timeout errors from external APIs

**Diagnosis**:
```bash
# Check error handler status
python tools/error_handler.py circuit-breakers

# View recent errors
python tools/error_handler.py summary --hours 1
```

**Solutions**:
- Increase API timeout in configuration
- Check network connectivity
- Verify external API status
- Adjust circuit breaker thresholds

### Performance Issues

#### Slow Response Times

**Diagnosis**:
```bash
# Run performance tests
python tools/performance_tests.py --quick

# Check metrics
python tools/monitoring.py metrics --format prometheus
```

**Optimization**:
- Increase worker pool size
- Enable caching where appropriate
- Optimize database queries
- Scale horizontally if needed

#### High CPU Usage

**Diagnosis**:
```bash
# Profile CPU usage
python -m cProfile -o profile.stats tools/main.py
python -c "import pstats; p = pstats.Stats('profile.stats'); p.sort_stats('cumulative').print_stats(20)"
```

**Solutions**:
- Optimize hot paths
- Reduce logging verbosity
- Implement request batching
- Use connection pooling

### Recovery Procedures

#### Service Recovery

```bash
#!/bin/bash
# service_recovery.sh

echo "Starting service recovery..."

# 1. Check service status
if systemctl is-active therapeutic-sound; then
    echo "Service is running, attempting restart..."
    systemctl restart therapeutic-sound
else
    echo "Service is stopped, attempting start..."
    systemctl start therapeutic-sound
fi

# 2. Wait for startup
sleep 10

# 3. Verify health
if /opt/therapeutic-sound-space-design/venv/bin/python tools/monitoring.py health | grep -q "healthy"; then
    echo "Service recovered successfully"
    exit 0
else
    echo "Service recovery failed"
    exit 1
fi
```

#### Data Recovery

```bash
#!/bin/bash
# data_recovery.sh

BACKUP_DIR=/backups
APP_DIR=/opt/therapeutic-sound-space-design

# 1. Stop service
systemctl stop therapeutic-sound

# 2. Restore from backup
if [ -f "$BACKUP_DIR/latest.tar.gz" ]; then
    tar -xzf "$BACKUP_DIR/latest.tar.gz" -C $APP_DIR
    echo "Data restored from backup"
else
    echo "No backup found"
    exit 1
fi

# 3. Verify configuration
cd $APP_DIR/app
python tools/config_manager.py validate

# 4. Start service
systemctl start therapeutic-sound

echo "Recovery complete"
```

---

## Security Hardening

### 1. File Permissions

```bash
# Restrict file permissions
chmod 750 /opt/therapeutic-sound-space-design
chmod 640 /opt/therapeutic-sound-space-design/config/*.yaml
chmod 600 /etc/therapeutic-sound/environment

# Set proper ownership
chown -R therapeutic-sound:therapeutic-sound /opt/therapeutic-sound-space-design
```

### 2. Network Security

```bash
# Firewall rules
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow from 127.0.0.1 to any port 9090  # Metrics only locally
sudo ufw enable
```

### 3. SSL/TLS Configuration

```nginx
# nginx.conf
server {
    listen 443 ssl http2;
    server_name therapeutic-sound.example.com;

    ssl_certificate /etc/nginx/ssl/fullchain.pem;
    ssl_certificate_key /etc/nginx/ssl/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    location / {
        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /metrics {
        proxy_pass http://localhost:9090/metrics;
        allow 127.0.0.1;
        deny all;
    }
}
```

---

## Backup Strategy

### Automated Backup Script

```bash
#!/bin/bash
# backup.sh

BACKUP_ROOT=/backups
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR=$BACKUP_ROOT/backup_$DATE

mkdir -p $BACKUP_DIR

# Backup configuration
tar -czf $BACKUP_DIR/config.tar.gz /opt/therapeutic-sound-space-design/config

# Backup data
tar -czf $BACKUP_DIR/data.tar.gz /opt/therapeutic-sound-space-design/data

# Backup database (if using PostgreSQL)
pg_dump -U therapeutic_user therapeutic_sound | gzip > $BACKUP_DIR/database.sql.gz

# Cleanup old backups (keep last 30 days)
find $BACKUP_ROOT -type d -mtime +30 -exec rm -rf {} \;

echo "Backup completed: $BACKUP_DIR"
```

Add to crontab:

```bash
# Daily backup at 2 AM
0 2 * * * /opt/therapeutic-sound-space-design/scripts/backup.sh
```

---

## Scaling Considerations

### Horizontal Scaling

```yaml
# docker-compose.scale.yml
version: '3.8'

services:
  app:
    image: therapeutic-sound-space-design:latest
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G
    environment:
      - DB_HOST=postgres
      - REDIS_HOST=redis

  load-balancer:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx-lb.conf:/etc/nginx/nginx.conf:ro
```

### Database Scaling

```yaml
# Consider read replicas for database scaling
database:
  read_replicas:
    - host: postgres-replica-1
      port: 5432
    - host: postgres-replica-2
      port: 5432
```

---

## Update Procedure

### Rolling Update

```bash
#!/bin/bash
# rolling_update.sh

VERSION=$1

if [ -z "$VERSION" ]; then
    echo "Usage: $0 <version>"
    exit 1
fi

echo "Starting rolling update to $VERSION..."

# 1. Pull new code
git fetch origin
git checkout $VERSION

# 2. Update dependencies
venv/bin/pip install -r requirements.txt

# 3. Run tests
venv/bin/python tools/integration_tests.py
if [ $? -ne 0 ]; then
    echo "Tests failed, aborting update"
    exit 1
fi

# 4. Graceful restart
systemctl reload therapeutic-sound

# 5. Verify health
sleep 30
if venv/bin/python tools/monitoring.py health | grep -q "healthy"; then
    echo "Update successful"
else
    echo "Update failed, rolling back"
    git checkout -
    systemctl restart therapeutic-sound
    exit 1
fi
```

---

## Support and Resources

### Documentation

- API Documentation: `docs/API_DOCUMENTATION.md`
- Monitoring Runbook: `docs/MONITORING_RUNBOOK.md`
- Main README: `README.md`

### Getting Help

- GitHub Issues: https://github.com/contributors/therapeutic-sound-space-design/issues
- Documentation: https://github.com/contributors/therapeutic-sound-space-design/wiki
- Email Support: support@therapeutic-sound.example.com

---

## Version Information

- **Guide Version**: 1.0.0
- **Last Updated**: 2026-07-13
- **Compatible With**: therapeutic-sound-space-design v1.0.0+
