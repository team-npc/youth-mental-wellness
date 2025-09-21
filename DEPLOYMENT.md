# 🚀 Deployment Guide - MindMitra

This guide provides comprehensive instructions for deploying the Youth Mental Wellness AI application in various environments.

## 📋 Pre-Deployment Checklist

### ✅ Prerequisites Complete
- [ ] Python 3.8+ installed
- [ ] Google Gemini API key obtained
- [ ] All dependencies installed
- [ ] Environment variables configured
- [ ] Application tested locally

### ✅ Security Configuration
- [ ] `.env` file contains all required keys
- [ ] Flask secret key is cryptographically secure
- [ ] API keys are not exposed in code
- [ ] CORS settings configured for production
- [ ] HTTPS configured (production only)

## 🔧 Environment Setup

### 1. Production Environment Variables

Create a production `.env` file:

```env
# Production Configuration
FLASK_ENV=production
FLASK_DEBUG=False

# Google Gemini API
GEMINI_API_KEY=your_production_api_key

# Security
FLASK_SECRET_KEY=your_very_secure_secret_key_here

# Application Settings
MAX_CONVERSATION_LENGTH=50
SESSION_TIMEOUT_MINUTES=30
CRISIS_ALERT_THRESHOLD=0.7

# Production Specific
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
```

### 2. Generate Secure Secret Key

```python
python -c "import secrets; print(secrets.token_hex(32))"
```

## 🖥️ Local Development Deployment

### Quick Start
```bash
# Activate virtual environment
source venv/bin/activate  # Mac/Linux
# or
venv\Scripts\activate     # Windows

# Start development server
python app.py
```

### Development Features Enabled
- Debug mode for detailed error messages
- Auto-reload on code changes
- Detailed logging
- CORS enabled for localhost

## 🌐 Production Deployment Options

### Option 1: Using Gunicorn (Recommended)

#### Install Gunicorn
```bash
pip install gunicorn
```

#### Basic Gunicorn Deployment
```bash
gunicorn --bind 0.0.0.0:8000 --workers 4 app:app
```

#### Advanced Gunicorn Configuration
```bash
gunicorn \
  --bind 0.0.0.0:8000 \
  --workers 4 \
  --worker-class gevent \
  --worker-connections 1000 \
  --timeout 30 \
  --keep-alive 2 \
  --max-requests 1000 \
  --max-requests-jitter 100 \
  --log-level info \
  --access-logfile - \
  --error-logfile - \
  app:app
```

#### Create Gunicorn Configuration File
```python
# gunicorn.conf.py
bind = "0.0.0.0:8000"
workers = 4
worker_class = "gevent"
worker_connections = 1000
timeout = 30
keepalive = 2
max_requests = 1000
max_requests_jitter = 100
preload_app = True
```

Run with configuration:
```bash
gunicorn -c gunicorn.conf.py app:app
```

### Option 2: Docker Deployment

#### Create Dockerfile
```dockerfile
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first (for better caching)
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Download NLTK data
RUN python -c "import nltk; nltk.download('punkt'); nltk.download('vader_lexicon'); nltk.download('stopwords')"

# Copy application code
COPY . .

# Create non-root user
RUN useradd --create-home --shell /bin/bash app && chown -R app:app /app
USER app

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Run application
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "4", "app:app"]
```

#### Build and Run Docker Container
```bash
# Build image
docker build -t mindmitra .

# Run container
docker run -d \
  --name mindmitra-app \
  -p 8000:8000 \
  --env-file .env \
  --restart unless-stopped \
  mindmitra
```

#### Docker Compose (Recommended)
```yaml
# docker-compose.yml
version: '3.8'

services:
  mindmitra:
    build: .
    ports:
      - "8000:8000"
    env_file:
      - .env
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    volumes:
      - ./logs:/app/logs

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - mindmitra
    restart: unless-stopped
```

Run with Docker Compose:
```bash
docker-compose up -d
```

### Option 3: Cloud Platform Deployment

#### Heroku Deployment

1. **Create Heroku app**:
```bash
heroku create mindmitra-app
```

2. **Set environment variables**:
```bash
heroku config:set GEMINI_API_KEY=your_api_key
heroku config:set FLASK_SECRET_KEY=your_secret_key
heroku config:set FLASK_ENV=production
```

3. **Create Procfile**:
```
web: gunicorn app:app
```

4. **Deploy**:
```bash
git push heroku main
```

#### Google Cloud Platform (App Engine)

1. **Create app.yaml**:
```yaml
runtime: python39

env_variables:
  GEMINI_API_KEY: "your_api_key"
  FLASK_SECRET_KEY: "your_secret_key"
  FLASK_ENV: "production"

automatic_scaling:
  min_instances: 1
  max_instances: 10
  target_cpu_utilization: 0.6

resources:
  cpu: 1
  memory_gb: 1
  disk_size_gb: 10
```

2. **Deploy**:
```bash
gcloud app deploy
```

#### AWS Elastic Beanstalk

1. **Install EB CLI**:
```bash
pip install awsebcli
```

2. **Initialize application**:
```bash
eb init mindmitra
```

3. **Create environment**:
```bash
eb create production
```

4. **Set environment variables**:
```bash
eb setenv GEMINI_API_KEY=your_api_key FLASK_SECRET_KEY=your_secret_key
```

5. **Deploy**:
```bash
eb deploy
```

## 🔒 SSL/HTTPS Configuration

### Using Let's Encrypt with Nginx

#### Install Certbot
```bash
sudo apt install certbot python3-certbot-nginx
```

#### Obtain SSL Certificate
```bash
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

#### Nginx Configuration
```nginx
# /etc/nginx/sites-available/mindmitra
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains";

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 📊 Monitoring & Logging

### Application Logging Configuration

Add to your production `app.py`:

```python
import logging
from logging.handlers import RotatingFileHandler
import os

if not app.debug:
    if not os.path.exists('logs'):
        os.mkdir('logs')
    
    file_handler = RotatingFileHandler('logs/mindmitra.log', 
                                       maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    
    app.logger.setLevel(logging.INFO)
    app.logger.info('MindMitra startup')
```

### Health Check Endpoint

The application includes a health check at `/health`:

```python
@app.route('/health')
def health_check():
    return {
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'version': '1.0'
    }
```

### System Monitoring

#### Using systemd (Linux)

Create service file `/etc/systemd/system/mindmitra.service`:

```ini
[Unit]
Description=MindMitra Mental Wellness Application
After=network.target

[Service]
User=mindmitra
Group=mindmitra
WorkingDirectory=/opt/mindmitra
Environment=PATH=/opt/mindmitra/venv/bin
EnvironmentFile=/opt/mindmitra/.env
ExecStart=/opt/mindmitra/venv/bin/gunicorn --bind 127.0.0.1:8000 app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start service:
```bash
sudo systemctl enable mindmitra
sudo systemctl start mindmitra
sudo systemctl status mindmitra
```

## 🔍 Performance Optimization

### Database Optimization
- Use in-memory storage for sessions
- Implement connection pooling
- Configure query optimization

### Caching Strategy
```python
# Add Redis for session caching
import redis
from flask_session import Session

app.config['SESSION_TYPE'] = 'redis'
app.config['SESSION_REDIS'] = redis.from_url('redis://localhost:6379')
Session(app)
```

### Load Balancing

#### Nginx Load Balancer Configuration
```nginx
upstream mindmitra_backend {
    least_conn;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
    server 127.0.0.1:8003;
    server 127.0.0.1:8004;
}

server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://mindmitra_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

## 🚨 Security Hardening

### Production Security Checklist
- [ ] HTTPS enforced
- [ ] Security headers configured
- [ ] Rate limiting implemented
- [ ] Input validation enabled
- [ ] Error messages sanitized
- [ ] API keys secured
- [ ] Session security configured
- [ ] CORS properly configured

### Rate Limiting Implementation
```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/api/chat', methods=['POST'])
@limiter.limit("10 per minute")
def chat():
    # Chat endpoint with rate limiting
    pass
```

## 🔄 Backup & Recovery

### Automated Backup Script
```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/backups/mindmitra"
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup application files
tar -czf $BACKUP_DIR/mindmitra_$DATE.tar.gz \
    /opt/mindmitra \
    --exclude=/opt/mindmitra/venv \
    --exclude=/opt/mindmitra/logs

# Backup environment configuration
cp /opt/mindmitra/.env $BACKUP_DIR/.env_$DATE

# Cleanup old backups (keep last 7 days)
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
```

## 📈 Scaling Considerations

### Horizontal Scaling
- Use load balancers
- Deploy multiple application instances
- Implement session sharing

### Vertical Scaling
- Increase server resources
- Optimize application performance
- Use caching strategies

## 🆘 Troubleshooting

### Common Issues

#### Issue: Import errors
**Solution**: Ensure virtual environment is activated and dependencies installed

#### Issue: API key errors
**Solution**: Verify `.env` file configuration and API key validity

#### Issue: Port binding errors
**Solution**: Check port availability and firewall settings

#### Issue: Memory issues
**Solution**: Increase server memory or optimize application

### Debug Mode
```bash
export FLASK_DEBUG=True
python app.py
```

### Log Analysis
```bash
# View application logs
tail -f logs/mindmitra.log

# View system logs
sudo journalctl -u mindmitra -f
```

## 📞 Support

For deployment issues:
1. Check logs for specific error messages
2. Verify all environment variables are set
3. Test API connectivity
4. Ensure all dependencies are installed
5. Check system resources availability

---

**🎯 Deployment Success**: Your MindMitra application should now be running securely in production, providing mental health support to users while maintaining privacy and security standards.