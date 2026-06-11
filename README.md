# Scottish Parliament Food Tracker

A comprehensive tool that reviews Scottish Parliament publications daily and highlights topics, debates, questions, discussions, and comments related to food, food systems, and adjacent topics.

## Features

- **Daily Automated Collection**: Fetches publications from Scottish Parliament Open Data API
- **Smart Classification**: NLP-based food-related content identification
- **Multi-source Analysis**: Processes debates, questions, committee reports, and official statements
- **Multiple Outputs**: Email digests, web dashboard, Slack notifications, RSS feeds
- **Trend Tracking**: Historical analysis of food policy discussions

## Architecture

```
Data Collection → Classification → Storage → Reporting
```

## Quick Start

```bash
# Clone repository
git clone https://github.com/jftjones-dotcom/scottish-parliament-food-tracker
cd scottish-parliament-food-tracker

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download NLP model
python -m spacy download en_core_web_sm

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Run the scraper
python -m src.main scan

# Start scheduler
python -m src.main

# Start API server
uvicorn src.api:app --reload
```

## Docker Setup

```bash
# Build and run with Docker Compose
docker-compose -f docker/docker-compose.yml up
```

## Directory Structure

```
.
├── src/
│   ├── __init__.py
│   ├── main.py                 # Entry point
│   ├── api.py                  # FastAPI web interface
│   ├── scheduler.py            # APScheduler configuration
│   ├── scrapers/
│   │   ├── __init__.py
│   │   ├── scottish_parliament.py  # SP API client
│   │   └── hansard.py              # UK Parliament API client
│   ├── classifiers/
│   │   ├── __init__.py
│   │   ├── food_classifier.py      # NLP classification
│   │   └── keywords.py             # Taxonomy
│   ├── db/
│   │   ├── __init__.py
│   │   ├── models.py           # Database models
│   │   └── connection.py       # DB configuration
│   ├── reporters/
│   │   ├── __init__.py
│   │   ├── email_digest.py     # Email generation
│   │   ├── slack_notifier.py   # Slack integration
│   │   └── rss_feed.py         # RSS generation
│   └── utils/
│       ├── __init__.py
│       ├── logger.py           # Logging setup
│       └── config.py           # Configuration management
├── tests/
│   ├── __init__.py
│   └── test_classifiers.py
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── .env.example
├── requirements.txt
├── setup.py
├── .gitignore
└── README.md
```

## Configuration

Copy `.env.example` to `.env` and configure:

```env
# Database
DATABASE_URL=postgresql://user:password@localhost/food_tracker

# API Keys
SLACK_WEBHOOK_URL=https://hooks.slack.com/...
SENDGRID_API_KEY=your_key_here

# Email
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your_email@example.com
SENDER_PASSWORD=your_app_password

# Scheduler
SCHEDULE_HOUR=9
SCHEDULE_MINUTE=0
TIMEZONE=Europe/London

# NLP Model
NLP_MODEL=en_core_web_sm
```

## Data Sources

- **Scottish Parliament**: `https://data.parliament.scot/`
- **UK Parliament Hansard**: `https://members.parliament.uk/api/`

## Classification Taxonomy

Food-related content includes:
- Food policy, food security, food systems
- Agriculture, farming, crops, livestock
- Nutrition, diet, health
- Food standards, safety, trade
- Food waste, sustainability
- Rural economy, land use
- Environmental impact, culinary heritage

## API Endpoints

- `GET /` - Health check
- `GET /api/publications` - List recent publications
- `GET /api/publications/{id}` - Get publication details
- `GET /api/stats` - Aggregated statistics
- `POST /api/scan` - Trigger manual scan
- `GET /api/rss` - RSS feed

## Database

PostgreSQL with models for:
- Publications
- Classifications
- Keywords
- Trends
- User subscriptions

## Reporting

- **Email Digest**: Daily/Weekly summaries with HTML formatting
- **Slack**: Real-time notifications with rich formatting
- **Dashboard**: Web UI via FastAPI
- **RSS Feed**: Automated subscriptions

## Development

```bash
# Run tests
pytest

# Format code
black src/

# Lint
flake8 src/

# Type checking
mypy src/
```

## Deployment

### Local
```bash
python -m src.main
```

### Docker
```bash
cd docker
docker-compose up
```

### Cloud Functions (AWS Lambda/Azure Functions)
1. Use `src.main:run_daily_scan` as the handler
2. Set environment variables from `.env`
3. Configure CloudWatch Events / Timer Triggers for daily execution

## License

MIT

## Contributing

Contributions welcome! Please open issues or pull requests.
