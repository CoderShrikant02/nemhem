# Deployment Guide - Minimax + DevStrall Flask Application

This guide covers multiple deployment options from local development to production cloud platforms.

## Table of Contents
1. [Local Development](#local-development)
2. [Production with Gunicorn](#production-with-gunicorn)
3. [Docker Deployment](#docker-deployment)
4. [Cloud Platforms](#cloud-platforms)

---

## Local Development

### Quick Start (Windows)

```powershell
# 1. Navigate to project
cd minimax-devstrall-flask

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file with your API keys
copy .env.example .env
# Edit .env with your keys

# 5. Run the application
python app.py
```

### Quick Start (macOS/Linux)

```bash
# 1. Navigate to project
cd minimax-devstrall-flask

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file with your API keys
cp .env.example .env
# Edit .env with your keys (nano .env)

# 5. Run the application
python app.py
```

Access at: **http://localhost:5000**

---

## Production with Gunicorn

### Why Gunicorn?
- Better concurrency handling
- Multiple worker processes
- Proper WSGI server implementation
- Production-ready

### Setup

```bash
# Already in requirements.txt
pip install gunicorn

# Run with 4 workers (adjust based on CPU cores)
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Advanced options
gunicorn \
  --workers 4 \
  --worker-class sync \
  --bind 0.0.0.0:5000 \
  --timeout 120 \
  --access-logfile - \
  --error-logfile - \
  app:app
```

### Systemd Service (Linux/macOS)

Create `/etc/systemd/system/minimax-gateway.service`:

```ini
[Unit]
Description=Minimax DevStrall Gateway
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/home/user/minimax-devstrall-flask
Environment="PATH=/home/user/minimax-devstrall-flask/venv/bin"
EnvironmentFile=/home/user/minimax-devstrall-flask/.env
ExecStart=/home/user/minimax-devstrall-flask/venv/bin/gunicorn \
    --workers 4 \
    --bind 0.0.0.0:5000 \
    --timeout 120 \
    app:app
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl daemon-reload
sudo systemctl start minimax-gateway
sudo systemctl enable minimax-gateway
sudo systemctl status minimax-gateway
```

### Nginx Reverse Proxy

Create `/etc/nginx/sites-available/minimax-gateway`:

```nginx
upstream app {
    server 127.0.0.1:5000;
}

server {
    listen 80;
    server_name your-domain.com;

    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    client_max_body_size 10M;

    location / {
        proxy_pass http://app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
        proxy_connect_timeout 60s;
    }

    location /status {
        access_log off;
        proxy_pass http://app;
    }
}
```

Enable:
```bash
sudo ln -s /etc/nginx/sites-available/minimax-gateway /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## Docker Deployment

### Build & Run

```bash
# 1. Build image
docker build -t minimax-devstrall-gateway .

# 2. Run container
docker run -d \
  --name minimax-gateway \
  -p 5000:5000 \
  -e MINIMAX_API_KEY=your_key \
  -e DEVSTRALL_API_KEY=your_key \
  -e DEBUG_MODE=False \
  minimax-devstrall-gateway

# 3. Check logs
docker logs -f minimax-gateway
```

### Docker Compose (Recommended)

```bash
# 1. Create/update .env file
cp .env.example .env
# Edit .env with your keys

# 2. Start services
docker-compose up -d

# 3. Check status
docker-compose ps

# 4. View logs
docker-compose logs -f

# 5. Stop services
docker-compose down
```

### Docker Registry Push

```bash
# Tag image
docker tag minimax-devstrall-gateway:latest your-registry/minimax-gateway:latest

# Push
docker push your-registry/minimax-gateway:latest

# Pull and run
docker run -d your-registry/minimax-gateway:latest
```

---

## Cloud Platforms

### Azure App Service

#### Method 1: Using Azure CLI

```bash
# 1. Create resource group
az group create -n minimax-rg -l eastus

# 2. Create App Service plan
az appservice plan create \
  -n minimax-plan \
  -g minimax-rg \
  --sku B1 \
  --is-linux

# 3. Create web app
az webapp create \
  -n minimax-gateway \
  -g minimax-rg \
  -p minimax-plan \
  --runtime "PYTHON|3.11"

# 4. Deploy from GitHub
az webapp deployment source config \
  -n minimax-gateway \
  -g minimax-rg \
  --repo-url https://github.com/your/repo \
  --branch main \
  --manual-integration

# 5. Set environment variables
az webapp config appsettings set \
  -n minimax-gateway \
  -g minimax-rg \
  --settings \
    MINIMAX_API_KEY="your_key" \
    DEVSTRALL_API_KEY="your_key" \
    DEBUG_MODE=False
```

#### Method 2: Using Azure Portal

1. Create App Service (Linux, Python 3.11)
2. Enable CI/CD from GitHub
3. Set environment variables in Configuration
4. Deploy

### Railway.app

1. Fork this repository to GitHub
2. Visit https://railway.app
3. Click "New Project"
4. Select "Deploy from GitHub"
5. Choose your forked repository
6. Add environment variables
7. Deploy!

### Render.com

1. Fork this repository
2. Visit https://render.com
3. Create new Web Service
4. Connect your GitHub repo
5. Configure:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn -w 4 -b 0.0.0.0:5000 app:app`
6. Add environment variables
7. Deploy

### Heroku (with Heroku CLI)

```bash
# 1. Login
heroku login

# 2. Create app
heroku create minimax-gateway

# 3. Set environment variables
heroku config:set MINIMAX_API_KEY=your_key
heroku config:set DEVSTRALL_API_KEY=your_key
heroku config:set DEBUG_MODE=False

# 4. Deploy
git push heroku main

# 5. Check logs
heroku logs --tail
```

### AWS (Elastic Beanstalk)

```bash
# 1. Install EB CLI
pip install awsebcli

# 2. Initialize
eb init -p python-3.11 minimax-gateway

# 3. Create environment
eb create minimax-env

# 4. Set environment variables
eb setenv MINIMAX_API_KEY=your_key DEVSTRALL_API_KEY=your_key

# 5. Deploy
git add .
git commit -m "Deploy to AWS"
eb deploy

# 6. Monitor
eb open
```

### Google Cloud Run

```bash
# 1. Setup gcloud CLI
gcloud init
gcloud auth login

# 2. Build and push to GCR
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/minimax-gateway

# 3. Deploy
gcloud run deploy minimax-gateway \
  --image gcr.io/YOUR_PROJECT_ID/minimax-gateway \
  --platform managed \
  --region us-central1 \
  --set-env-vars MINIMAX_API_KEY=your_key,DEVSTRALL_API_KEY=your_key

# 4. Check status
gcloud run services list
```

---

## Performance Optimization

### Gunicorn Worker Configuration

```bash
# Calculate optimal workers
# Formula: (2 * CPU_cores) + 1

# For 4 cores:
gunicorn -w 9 -b 0.0.0.0:5000 app:app

# For 2 cores:
gunicorn -w 5 -b 0.0.0.0:5000 app:app
```

### Load Balancing

Use Nginx or cloud provider's load balancer:

```nginx
upstream backend {
    server app1:5000 weight=1;
    server app2:5000 weight=1;
    server app3:5000 weight=1;
    
    keepalive 32;
}
```

### Caching (Future)

Redis can cache responses:

```python
from redis import Redis
cache = Redis(host='localhost', port=6379)
```

---

## Monitoring & Logging

### Log Aggregation

```bash
# View logs
tail -f app.log

# Rotate logs daily
logrotate -f /etc/logrotate.d/minimax-gateway
```

### Health Checks

```bash
# Test endpoint
curl http://your-domain.com/status

# Expected response
{
  "status": "healthy",
  "apis_configured": {
    "minimax": true,
    "devstrall": true
  }
}
```

### Monitoring Tools

- **Datadog**: APM monitoring
- **New Relic**: Performance tracking
- **Sentry**: Error tracking
- **Prometheus**: Metrics collection

---

## Scaling Strategies

### Horizontal Scaling
- Deploy multiple instances
- Use load balancer
- Share database/cache layer

### Vertical Scaling
- Increase server resources
- Optimize code
- Add caching

### Auto-Scaling (Cloud Native)
- AWS Auto Scaling Groups
- Google Cloud Auto Scaling
- Azure Virtual Machine Scale Sets

---

## Troubleshooting

### Port Already in Use
```bash
# Find process using port
lsof -i :5000

# Kill process
kill -9 <PID>
```

### Permission Denied
```bash
# Fix file permissions
chmod +x app.py
sudo chown -R www-data: /app/minimax-devstrall-flask
```

### High Memory Usage
```bash
# Check memory
ps aux | grep gunicorn

# Restart service
sudo systemctl restart minimax-gateway
```

### SSL Certificate Issues
```bash
# Generate with Let's Encrypt
sudo certbot certonly --webroot -w /var/www/minimax -d your-domain.com

# Auto-renew
sudo systemctl enable certbot.timer
```

---

## Deployment Checklist

- [ ] API keys configured in .env
- [ ] Dependencies installed (pip install -r requirements.txt)
- [ ] Tested locally (python app.py)
- [ ] Security: No .env in git, HTTPS enabled
- [ ] Logs configured and rotating
- [ ] Health checks working
- [ ] Monitoring setup
- [ ] Backup strategy in place
- [ ] Scaling plan ready
- [ ] Documentation updated

---

## Support & Resources

- GitHub Issues: Report bugs
- Email: support@example.com
- Docs: See README.md
- API Docs: /config endpoint

---

Last Updated: January 20, 2025
