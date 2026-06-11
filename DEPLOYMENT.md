# Deployment Guide

Complete guide to deploy the Scottish Parliament Food Tracker in various environments.

## Table of Contents

1. [Local Development](#local-development)
2. [Docker (Recommended for Testing)](#docker)
3. [AWS](#aws)
4. [Railway](#railway-simple--recommended)
5. [Heroku](#heroku)
6. [DigitalOcean](#digitalocean)
7. [Google Cloud](#google-cloud)

---

## Local Development

### Prerequisites
- Python 3.9+
- PostgreSQL 12+
- Git

### Setup

```bash
# Clone repository
git clone https://github.com/jftjones-dotcom/scottish-parliament-food-tracker
cd scottish-parliament-food-tracker

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download NLP model
python -m spacy download en_core_web_sm

# Create logs and data directories
mkdir -p logs data

# Setup database
createdb food_tracker  # or use pgAdmin

# Configure environment
cp .env.example .env
# Edit .env with your PostgreSQL credentials and settings
```

### Configuration

Edit `.env`:
```env
DATABASE_URL=postgresql://username:password@localhost:5432/food_tracker
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password
# ... other settings
```

### Run

```bash
# Single scan
python -m src.main scan

# Start scheduler (daily runs)
python -m src.main

# In another terminal, start API server
uvicorn src.api:app --reload
# Visit http://localhost:8000/docs
```

---

## Docker

### Prerequisites
- Docker
- Docker Compose

### Quick Start

```bash
# Navigate to docker directory
cd docker

# Create .env from template
cp ../.env.example .env

# Edit .env with your settings
nano .env

# Build and run
docker-compose up -d

# View logs
docker-compose logs -f app

# Stop
docker-compose down
```

### Using Docker Hub Image (Optional)

```bash
# Build and push your own image (requires Docker Hub account)
docker build -f docker/Dockerfile -t yourusername/sp-food-tracker:latest .
docker push yourusername/sp-food-tracker:latest
```

### Verify Deployment

```bash
# Check container is running
docker-compose ps

# Access API
curl http://localhost:8000/

# Trigger manual scan
curl -X POST http://localhost:8000/api/scan

# View logs
docker-compose logs app
```

---

## AWS

### Option 1: AWS Lambda (Serverless - Cheapest)

**Pros**: Pay per invocation, auto-scaling, no server management
**Cons**: 15-min execution limit, cold starts

#### Setup

1. **Create IAM Role**
   - Go to AWS IAM Console
   - Create role: `lambda-food-tracker-role`
   - Attach policies:
     - `AWSLambdaFullAccess`
     - `AmazonRDSFullAccess`
     - `CloudWatchLogsFullAccess`

2. **Create RDS PostgreSQL Database**
   ```bash
   # Via AWS Console:
   # - Engine: PostgreSQL 14
   # - Instance: db.t3.micro (free tier)
   # - DB name: food_tracker
   # - Username: admin
   # - Password: (strong password)
   ```

3. **Deploy Lambda Function**
   ```bash
   # Install AWS CLI
   pip install awscli

   # Package application
   zip -r lambda_deployment.zip src/ requirements.txt .env

   # Upload to Lambda
   aws lambda create-function \
     --function-name sp-food-tracker \
     --runtime python3.11 \
     --role arn:aws:iam::ACCOUNT_ID:role/lambda-food-tracker-role \
     --handler src.main:run_daily_scan \
     --zip-file fileb://lambda_deployment.zip \
     --timeout 900 \
     --memory-size 512 \
     --environment Variables="{DATABASE_URL=postgresql://...}"
   ```

4. **Schedule Daily Execution**
   - Go to EventBridge (CloudWatch Events)
   - Create rule: `food-tracker-daily`
   - Schedule: `cron(9 0 * * ? *)` (9 AM UTC daily)
   - Target: Lambda function `sp-food-tracker`

5. **Enable RDS Access**
   - RDS security group: Allow port 5432 from Lambda security group

### Option 2: AWS EC2 (VPS-like)

**Pros**: Full control, no execution limits
**Cons**: Manual server management

#### Setup

1. **Launch EC2 Instance**
   ```bash
   # Instance Type: t3.micro (free tier)
   # AMI: Ubuntu 22.04 LTS
   # Security Group: Allow 22 (SSH), 80 (HTTP), 443 (HTTPS), 5432 (optional)
   ```

2. **Connect and Setup**
   ```bash
   # SSH into instance
   ssh -i your-key.pem ubuntu@your-instance-ip

   # Update system
   sudo apt update && sudo apt upgrade -y

   # Install dependencies
   sudo apt install -y python3.11 python3-pip postgresql postgresql-contrib nginx

   # Clone repository
   git clone https://github.com/jftjones-dotcom/scottish-parliament-food-tracker
   cd scottish-parliament-food-tracker

   # Create venv and install
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm

   # Configure
   cp .env.example .env
   nano .env  # Edit with production values

   # Create logs/data directories
   mkdir -p logs data
   sudo chown -R $USER:$USER logs data
   ```

3. **Setup Systemd Service**
   ```bash
   # Create service file
   sudo nano /etc/systemd/system/sp-food-tracker.service
   ```

   ```ini
   [Unit]
   Description=Scottish Parliament Food Tracker
   After=network.target postgresql.service

   [Service]
   Type=simple
   User=ubuntu
   WorkingDirectory=/home/ubuntu/scottish-parliament-food-tracker
   Environment="PATH=/home/ubuntu/scottish-parliament-food-tracker/venv/bin"
   ExecStart=/home/ubuntu/scottish-parliament-food-tracker/venv/bin/python -m src.main
   Restart=always
   RestartSec=10

   [Install]
   WantedBy=multi-user.target
   ```

   ```bash
   # Enable and start
   sudo systemctl daemon-reload
   sudo systemctl enable sp-food-tracker
   sudo systemctl start sp-food-tracker
   sudo systemctl status sp-food-tracker
   ```

4. **Setup Nginx Reverse Proxy**
   ```bash
   # Create Nginx config
   sudo nano /etc/nginx/sites-available/sp-food-tracker
   ```

   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }

       location /api {
           proxy_pass http://localhost:8000/api;
           proxy_set_header Host $host;
       }
   }
   ```

   ```bash
   # Enable site
   sudo ln -s /etc/nginx/sites-available/sp-food-tracker /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

5. **SSL with Let's Encrypt**
   ```bash
   sudo apt install certbot python3-certbot-nginx
   sudo certbot --nginx -d your-domain.com
   ```

---

## Railway (Simple & Recommended ⭐)

**Best for**: Easy deployment with minimal DevOps knowledge

### Setup

1. **Create Railway Account**
   - Go to [railway.app](https://railway.app)
   - Sign up with GitHub

2. **Deploy Repository**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose `scottish-parliament-food-tracker`
   - Confirm deployment

3. **Add PostgreSQL Database**
   - In Railway dashboard, click "Add Service"
   - Select "PostgreSQL"
   - Create database

4. **Configure Environment**
   - Go to project Variables
   - Add from `.env.example`:
     ```
     DATABASE_URL=postgres://... (auto-generated)
     SENDER_EMAIL=your_email@gmail.com
     SENDER_PASSWORD=your_app_password
     SLACK_WEBHOOK_URL=...
     SCHEDULE_HOUR=9
     SCHEDULE_MINUTE=0
     TIMEZONE=Europe/London
     ```

5. **Set Start Command**
   - Go to Deployment settings
   - Set start command: `python -m src.main`

6. **Monitor**
   - View logs in dashboard
   - Check deployment status

### Important Notes
- Railway runs your app continuously
- Use `/api/scan` endpoint to trigger manual scans
- Check logs for errors: Dashboard → Logs tab

---

## Heroku

**Note**: Heroku free tier ended. This requires paid dyno.

### Setup

```bash
# Install Heroku CLI
brew tap heroku/brew && brew install heroku

# Login
heroku login

# Create app
heroku create your-app-name

# Add PostgreSQL
heroku addons:create heroku-postgresql:standard-0

# Add environment variables
heroku config:set SENDER_EMAIL=your_email@gmail.com
heroku config:set SENDER_PASSWORD=your_app_password
heroku config:set SLACK_WEBHOOK_URL=...

# Create Procfile in root directory
echo "web: uvicorn src.api:app --host 0.0.0.0 --port \$PORT" > Procfile
echo "worker: python -m src.main" >> Procfile

# Deploy
git push heroku main

# View logs
heroku logs --tail

# Trigger manual scan
curl https://your-app-name.herokuapp.com/api/scan -X POST
```

---

## DigitalOcean

**Best for**: Mid-scale deployments, affordable VPS

### Setup via App Platform (Easiest)

1. **Connect GitHub Account**
   - Go to DigitalOcean > App Platform
   - Authorize GitHub

2. **Create App**
   - Select repository: `scottish-parliament-food-tracker`
   - Auto-detect configuration

3. **Configure Services**
   - Add PostgreSQL database
   - Add environment variables from `.env.example`

4. **Deploy**
   - Click "Deploy"
   - Monitor deployment progress

### Setup via Droplet (VPS)

```bash
# Create Droplet
# - Size: $5/month (1GB RAM)
# - OS: Ubuntu 22.04

# SSH in
ssh root@your_droplet_ip

# Follow EC2 setup instructions above
# (Same as AWS EC2 but on DigitalOcean)
```

---

## Google Cloud

### Setup with Cloud Run (Serverless)

1. **Build Docker Image**
   ```bash
   gcloud builds submit --tag gcr.io/PROJECT_ID/sp-food-tracker:latest
   ```

2. **Deploy to Cloud Run**
   ```bash
   gcloud run deploy sp-food-tracker \
     --image gcr.io/PROJECT_ID/sp-food-tracker:latest \
     --platform managed \
     --region us-central1 \
     --set-env-vars DATABASE_URL=postgresql://...
   ```

3. **Create Cloud Scheduler Job**
   - Go to Cloud Scheduler
   - Create job: `food-tracker-daily`
   - Frequency: `0 9 * * *` (9 AM daily)
   - Target: HTTP POST to Cloud Run URL `/api/scan`

### Setup with Compute Engine (VPS)

Follow same steps as AWS EC2 / DigitalOcean above.

---

## Monitoring & Maintenance

### Health Checks

```bash
# Check service status
curl https://your-app.com/

# Trigger manual scan
curl -X POST https://your-app.com/api/scan

# Get statistics
curl https://your-app.com/api/stats

# View logs
docker-compose logs -f app  # Docker
heroku logs --tail          # Heroku
```

### Database Backups

```bash
# Local PostgreSQL
pg_dump food_tracker > backup.sql
psql food_tracker < backup.sql

# AWS RDS (via AWS Console or CLI)
aws rds create-db-snapshot \
  --db-instance-identifier food-tracker \
  --db-snapshot-identifier food-tracker-backup-date
```

### Email Configuration Troubleshooting

If emails not sending:
1. Check SENDER_EMAIL and SENDER_PASSWORD
2. Gmail: Enable "App Passwords" (not regular password)
3. Other providers: Use SMTP credentials
4. Check logs for SMTP errors

### Slack Configuration Troubleshooting

If Slack notifications not working:
1. Generate new webhook URL from Slack
2. Test webhook:
   ```bash
   curl -X POST -H 'Content-type: application/json' \
     --data '{"text":"Test"}' \
     YOUR_WEBHOOK_URL
   ```

---

## Cost Estimates (Monthly)

| Platform | Cost | Pros | Cons |
|----------|------|------|------|
| **Local** | $0 | Free, full control | Must run 24/7 |
| **Docker** | $0-$5 | Portable, easy | Need VPS |
| **AWS Lambda** | $1-$10 | Cheap, scalable | Limited time |
| **AWS EC2** | $5-$20 | Full control | Manual management |
| **Railway** | $5-$20 | Easy deployment | Less control |
| **DigitalOcean** | $5-$20 | Affordable | Manual setup |
| **Heroku** | $25+ | Simple | Expensive |
| **Google Cloud** | $1-$10 | Scalable | Complex setup |

---

## Recommended Setup

For **most users**:
1. **Development**: Local + Docker
2. **Production**: Railway or DigitalOcean App Platform (easiest)
3. **Serverless**: AWS Lambda + CloudWatch Events (cheapest)

---

## Support

Issues? Check:
1. Logs in deployment dashboard
2. Environment variables are set correctly
3. Database connection works: `psql $DATABASE_URL`
4. API responds: `curl https://your-app.com/`

---

## Next Steps

After deployment:

1. **Monitor First Run**
   - Check logs for errors
   - Verify email/Slack notifications work

2. **Customize Scheduling**
   - Adjust `SCHEDULE_HOUR` and `SCHEDULE_MINUTE`
   - Change `TIMEZONE` if needed

3. **Add Email Recipients**
   - Update `DEFAULT_EMAIL_RECIPIENTS` in environment

4. **Monitor Trends**
   - Access dashboard at your app URL
   - Review API statistics endpoint

Happy deploying! 🚀
