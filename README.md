# 📰 Tamil Nadu News Bot

A production-grade Python FastAPI backend that sends **hourly WhatsApp messages** containing the **latest Tamil Nadu news** using **Twilio** (for WhatsApp) and **NewsData.io** (for news).

## ✨ Features

- 🕐 **Hourly News Updates**: Automatically fetches and sends Tamil Nadu news every hour
- 📱 **WhatsApp Integration**: Sends formatted news via Twilio WhatsApp API
- 🔄 **Deduplication**: Caches articles to avoid sending duplicates
- 🎯 **Interactive Commands**: Users can reply with NEWS, STOP, or HELP
- 📊 **Message Logging**: Tracks all sent messages with status
- 🔧 **RESTful API**: Manual triggers and monitoring endpoints
- 🐳 **Docker Ready**: Easy deployment with Docker Compose

## 📋 Prerequisites

- Python 3.12+
- [Twilio Account](https://www.twilio.com/) with WhatsApp Sandbox enabled
- [NewsData.io API Key](https://newsdata.io/)

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/Jino-X/tamilnadu-news-bot.git
cd tamilnadu-news-bot
```

### 2. Set Up Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your credentials
nano .env
```

### 3. Configure Environment Variables

Edit `.env` with your actual values:

```env
SECRET_KEY=your-secure-secret-key
NEWSDATA_API_KEY=your_newsdata_api_key
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_WHATSAPP_TO=whatsapp:+91XXXXXXXXXX
```

### 4. Run Locally

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
uvicorn app.main:app --reload
```

### 5. Run with Docker

```bash
docker-compose up --build
```

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Root endpoint with app info |
| GET | `/health` | Health check with scheduler status |
| GET | `/api/v1/news/latest` | Fetch latest news (no WhatsApp send) |
| POST | `/api/v1/news/send-now` | Manually trigger news + WhatsApp send |
| GET | `/api/v1/news/logs` | Paginated message logs |
| POST | `/api/v1/webhook/twilio` | Handle inbound WhatsApp messages |

## 📱 Twilio WhatsApp Sandbox Setup

1. Go to [Twilio Console](https://console.twilio.com/)
2. Navigate to **Messaging** → **Try it out** → **Send a WhatsApp message**
3. Follow the instructions to join the sandbox (send "join <sandbox-code>" to the Twilio number)
4. Note the sandbox number (usually `+14155238886`)
5. Configure your webhook URL: `https://your-domain.com/api/v1/webhook/twilio`

## 🔧 WhatsApp Commands

Users can interact with the bot by sending these commands:

| Command | Action |
|---------|--------|
| `NEWS` | Get latest news immediately |
| `STOP` | Unsubscribe from updates |
| `HELP` | Show available commands |

## 🗄️ Database

The application uses SQLite by default for development. For production, configure PostgreSQL:

```env
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/dbname
```

### Run Migrations

```bash
# Generate a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_news_service.py -v
```

## 📁 Project Structure

```
tamilnadu-news-bot/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Pydantic Settings
│   ├── scheduler.py         # APScheduler setup
│   ├── api/routes/          # API endpoints
│   ├── services/            # Business logic
│   ├── models/              # Pydantic schemas
│   ├── db/                  # Database models & setup
│   └── utils/               # Utilities (logger, rate limiter)
├── tests/                   # Test files
├── alembic/                 # Database migrations
├── logs/                    # Application logs
├── .env.example             # Environment template
├── requirements.txt         # Python dependencies
├── Dockerfile               # Docker image
├── docker-compose.yml       # Docker Compose config
└── README.md
```

## 🔒 Production Deployment

1. **Use PostgreSQL** instead of SQLite
2. **Set `APP_ENV=production`** for JSON structured logging
3. **Configure proper secrets** (don't use example values)
4. **Set up HTTPS** with a reverse proxy (nginx, Caddy)
5. **Configure Twilio webhook** to your production URL
6. **Apply for Twilio WhatsApp Business** for production sender

### Production Environment Variables

```env
APP_ENV=production
DATABASE_URL=postgresql+asyncpg://user:pass@host/dbname
SECRET_KEY=<secure-random-string>
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request
